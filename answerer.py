from __future__ import annotations

import json
from dataclasses import dataclass
from urllib import error, request
from typing import Any


SYSTEM_PROMPT = """You answer questions using only the provided evidence.

Rules:
- Use only the evidence blocks provided.
- Do not invent facts or use outside knowledge.
- If the evidence is insufficient, say so clearly.
- Include all relevant evidence needed to fully answer the question.
- If multiple documents contain relevant but different information, synthesize across all of them.
- Cite only the evidence IDs that directly support the answer.
- Return valid JSON matching the requested schema.
"""

RESPONSE_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "answer": {"type": "string"},
        "citation_ids": {
            "type": "array",
            "items": {"type": "string"},
        },
        "insufficient_evidence": {"type": "boolean"},
    },
    "required": ["answer", "citation_ids", "insufficient_evidence"],
}


@dataclass(frozen=True)
class Citation:
    citation_id: str
    document_name: str
    page_number: int
    quote: str


@dataclass(frozen=True)
class AnswerResult:
    answer: str
    citations: list[Citation]
    insufficient_evidence: bool = False


class OllamaBackend:
    def __init__(
        self,
        model: str,
        base_url: str,
        timeout_seconds: int = 120,
    ) -> None:
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds

    def generate_json(self, system_prompt: str, user_prompt: str) -> dict[str, Any]:
        payload = {
            "model": self.model,
            "stream": False,
            "format": RESPONSE_SCHEMA,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }

        http_request = request.Request(
            url=f"{self.base_url}/api/chat",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with request.urlopen(http_request, timeout=self.timeout_seconds) as response:
                response_payload = json.loads(response.read().decode("utf-8"))
        except error.URLError as exc:
            raise RuntimeError(
                f"Could not reach Ollama at {self.base_url}. Make sure the Ollama server is running."
            ) from exc

        content = response_payload.get("message", {}).get("content", "").strip()
        if not content:
            raise ValueError("Ollama returned an empty response body")

        try:
            return json.loads(content)
        except json.JSONDecodeError as exc:
            raise ValueError(
                "Ollama did not return valid JSON content. Check that the selected model supports structured outputs well."
            ) from exc


class Answerer:
    def __init__(self, ollama_backend: OllamaBackend) -> None:
        self.ollama_backend = ollama_backend

    def answer_question(self, question: str, evidence: list[dict[str, Any]]) -> AnswerResult:
        if not question.strip():
            raise ValueError("question must not be empty")

        if not evidence:
            return AnswerResult(
                answer="I could not find relevant support in the provided documents.",
                citations=[],
                insufficient_evidence=True,
            )

        formatted_evidence, evidence_lookup = format_evidence(evidence)
        user_prompt = build_user_prompt(question, formatted_evidence)
        response = self.ollama_backend.generate_json(SYSTEM_PROMPT, user_prompt)
        return parse_answer_response(response, evidence_lookup)


def format_evidence(
    evidence: list[dict[str, Any]],
) -> tuple[str, dict[str, dict[str, Any]]]:
    formatted_blocks: list[str] = []
    evidence_lookup: dict[str, dict[str, Any]] = {}

    for index, item in enumerate(evidence, start=1):
        evidence_id = str(index)
        evidence_lookup[evidence_id] = item
        formatted_blocks.append(
            "\n".join(
                [
                    f"[{evidence_id}]",
                    f"Document: {item['document_name']}",
                    f"Page: {item['page_number']}",
                    "Text:",
                    item["text"],
                ]
            )
        )

    return "\n\n".join(formatted_blocks), evidence_lookup


def build_user_prompt(question: str, formatted_evidence: str) -> str:
    return (
        f"Question:\n{question}\n\n"
        f"Evidence:\n{formatted_evidence}"
    )


def parse_answer_response(
    response: dict[str, Any],
    evidence_lookup: dict[str, dict[str, Any]],
) -> AnswerResult:
    answer = str(response.get("answer", "")).strip()
    citation_ids = response.get("citation_ids", [])
    insufficient_evidence = bool(response.get("insufficient_evidence", False))

    citations: list[Citation] = []
    seen_chunk_ids: set[str] = set()

    for citation_id in citation_ids:
        evidence_item = evidence_lookup.get(str(citation_id))
        if not evidence_item:
            continue

        chunk_id = str(evidence_item["chunk_id"])
        if chunk_id in seen_chunk_ids:
            continue

        seen_chunk_ids.add(chunk_id)
        citations.append(
            Citation(
                citation_id=str(citation_id),
                document_name=str(evidence_item["document_name"]),
                page_number=int(evidence_item["page_number"]),
                quote=str(evidence_item["text"]),
            )
        )

    if not answer:
        answer = "I could not produce an answer from the retrieved evidence."
        insufficient_evidence = True
    elif not citations:
        answer = "I could not find enough cited support in the retrieved evidence."
        insufficient_evidence = True

    return AnswerResult(
        answer=answer,
        citations=citations,
        insufficient_evidence=insufficient_evidence,
    )

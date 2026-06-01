from __future__ import annotations

from typing import Any
from pathlib import Path

from fastmcp import FastMCP
from fastmcp.server.lifespan import lifespan

from answerer import Answerer, OllamaBackend
from ingest import ingest_documents
from retrieval import RetrievalIndex, build_retrieval_index

DATA_DIR = Path(__file__).resolve().parent / "data"
DEFAULT_TOP_K = 10

retrieval_index: RetrievalIndex | None = None
answerer: Answerer | None = None


def initialize_components() -> None:
    global retrieval_index, answerer

    chunks = ingest_documents(data_dir=DATA_DIR)

    retrieval_index = build_retrieval_index(chunks)
    answerer = Answerer(OllamaBackend(model="mistral:instruct", base_url="http://localhost:11434"))


@lifespan
async def app_lifespan(server: FastMCP):
    initialize_components()
    yield


mcp = FastMCP("Document QA MCP Server", lifespan=app_lifespan)


@mcp.tool
def query_documents(question: str, k: int = DEFAULT_TOP_K) -> dict[str, Any]:
    """Answer a question using the indexed PDF documents and return citations."""
    evidence = retrieval_index.search(question, k=k)
    result = answerer.answer_question(question, evidence)

    return {
        "answer": result.answer,
        "citations": [
            {
                "citation_id": citation.citation_id,
                "document_name": citation.document_name,
                "page_number": citation.page_number,
                "quote": citation.quote,
            }
            for citation in result.citations
        ],
    }


if __name__ == "__main__":
    mcp.run()

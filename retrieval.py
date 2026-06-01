from __future__ import annotations

from typing import Any

import chromadb
from sentence_transformers import SentenceTransformer

from ingest import ChunkDocument


DEFAULT_COLLECTION_NAME = "documents"
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"
DEFAULT_CANDIDATE_K = 15
DEFAULT_PER_DOCUMENT_LIMIT = 3


class RetrievalIndex:
    def __init__(
        self,
        collection_name: str,
        model_name: str,
    ) -> None:
        self.collection_name = collection_name
        self.embedding_model = SentenceTransformer(model_name)
        self.chroma_client = chromadb.EphemeralClient()
        self.collection = None
        self.chunk_count = 0

    def build(self, chunks: list[ChunkDocument]) -> None:
        self.collection = self.chroma_client.create_collection(name=self.collection_name)
        self.chunk_count = 0

        if not chunks:
            return

        embeddings = self.embed_texts([chunk.text for chunk in chunks])
        self.collection.add(
            ids=[chunk.chunk_id for chunk in chunks],
            documents=[chunk.text for chunk in chunks],
            metadatas=[chunk.metadata for chunk in chunks],
            embeddings=embeddings,
        )
        self.chunk_count = len(chunks)

    def search(self, query: str, k: int = 5) -> list[dict[str, Any]]:
        if not query.strip():
            raise ValueError("query must not be empty")
        if k <= 0:
            raise ValueError("k must be greater than 0")
        if self.chunk_count == 0:
            return []

        query_embedding = self.embed_query(query)
        response = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=min(DEFAULT_CANDIDATE_K, self.chunk_count),
        )

        raw_results = self._format_results(response)
        return self._diversify_results(raw_results, k=k)

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        embeddings = self.embedding_model.encode(
            texts,
            normalize_embeddings=True,
        )
        return embeddings.tolist()

    def embed_query(self, query: str) -> list[float]:
        return self.embed_texts([query])[0]

    def _format_results(self, response: dict[str, Any]) -> list[dict[str, Any]]:
        ids = response.get("ids", [[]])[0]
        documents = response.get("documents", [[]])[0]
        metadatas = response.get("metadatas", [[]])[0]
        distances = response.get("distances", [[]])[0]

        results: list[dict[str, Any]] = []
        for chunk_id, document, metadata, distance in zip(
            ids, documents, metadatas, distances
        ):
            result = {
                "chunk_id": chunk_id,
                "text": document,
                "distance": distance,
            }
            if metadata:
                result.update(metadata)
            results.append(result)

        return results

    def _diversify_results(
        self,
        results: list[dict[str, Any]],
        k: int,
        per_document_limit: int = DEFAULT_PER_DOCUMENT_LIMIT,
    ) -> list[dict[str, Any]]:
        diversified_results: list[dict[str, Any]] = []
        per_document_counts: dict[str, int] = {}

        for item in results:
            document_name = str(item["document_name"])
            current_count = per_document_counts.get(document_name, 0)
            if current_count >= per_document_limit:
                continue

            diversified_results.append(item)
            per_document_counts[document_name] = current_count + 1

            if len(diversified_results) >= k:
                break

        return diversified_results


def build_retrieval_index(
    chunks: list[ChunkDocument],
    collection_name: str = DEFAULT_COLLECTION_NAME,
    model_name: str = EMBEDDING_MODEL_NAME,
) -> RetrievalIndex:
    index = RetrievalIndex(
        collection_name=collection_name,
        model_name=model_name,
    )
    index.build(chunks)
    return index

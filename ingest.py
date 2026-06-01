from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import fitz


CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150


@dataclass(frozen=True)
class PageDocument:
    document_name: str
    page_number: int
    text: str
    title: str | None = None


@dataclass(frozen=True)
class ChunkDocument:
    chunk_id: str
    text: str
    metadata: dict[str, str | int]


def discover_pdfs(data_dir: str | os.PathLike[str]) -> list[Path]:
    pdf_paths = sorted(Path(data_dir).glob("*.pdf"))
    if not pdf_paths:
        raise FileNotFoundError(f"No PDF files found in {Path(data_dir).resolve()}")
    return pdf_paths


def extract_pages(pdf_path: str | os.PathLike[str]) -> list[PageDocument]:
    pdf = fitz.open(pdf_path)
    title = pdf.metadata.get("title") or Path(pdf_path).stem
    pages: list[PageDocument] = []

    for page_index in range(len(pdf)):
        page = pdf.load_page(page_index)
        text = page.get_text("text").strip()
        if not text:
            continue

        pages.append(
            PageDocument(
                document_name=Path(pdf_path).name,
                page_number=page_index + 1,
                text=normalize_whitespace(text),
                title=title,
            )
        )

    pdf.close()
    return pages


def normalize_whitespace(text: str) -> str:
    return " ".join(text.split())


def chunk_pages(
    pages: Iterable[PageDocument],
    chunk_size: int = CHUNK_SIZE,
    chunk_overlap: int = CHUNK_OVERLAP,
) -> list[ChunkDocument]:
    if chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap must be smaller than chunk_size")

    chunks: list[ChunkDocument] = []

    for page in pages:
        start = 0
        chunk_index = 0

        while start < len(page.text):
            end = min(start + chunk_size, len(page.text))
            chunk_text = page.text[start:end].strip()
            if chunk_text:
                metadata: dict[str, str | int] = {
                    "document_name": page.document_name,
                    "page_number": page.page_number,
                    "chunk_index": chunk_index,
                    "char_start": start,
                    "char_end": end,
                }
                if page.title:
                    metadata["title"] = page.title

                chunks.append(
                    ChunkDocument(
                        chunk_id=f"{page.document_name}:p{page.page_number}:c{chunk_index}",
                        text=chunk_text,
                        metadata=metadata,
                    )
                )

            if end >= len(page.text):
                break

            start = end - chunk_overlap
            chunk_index += 1

    return chunks


def ingest_documents(data_dir: str | os.PathLike[str] = "data"):
    pdf_paths = discover_pdfs(data_dir)

    pages: list[PageDocument] = []
    for pdf_path in pdf_paths:
        pages.extend(extract_pages(pdf_path))

    chunks = chunk_pages(pages)

    return chunks

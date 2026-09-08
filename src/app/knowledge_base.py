"""Local RAG pipeline: documents → chunking → embeddings → Chroma → retrieval."""

from __future__ import annotations

import os
import re
from pathlib import Path

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

KNOWLEDGE_DIR = Path(__file__).parent / "data" / "knowledge"
CHROMA_DIR = Path(__file__).parent / "data" / "chroma_db"

_chunks: list[Document] | None = None
_vectorstore = None


def _load_documents() -> list[Document]:
    docs: list[Document] = []
    for path in sorted(KNOWLEDGE_DIR.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        docs.append(Document(page_content=text, metadata={"source": path.name, "title": path.stem.replace("_", " ")}))
    return docs


def _get_chunks() -> list[Document]:
    global _chunks
    if _chunks is None:
        splitter = RecursiveCharacterTextSplitter(chunk_size=400, chunk_overlap=80)
        _chunks = splitter.split_documents(_load_documents())
    return _chunks


def _use_api_embeddings() -> bool:
    return bool(os.getenv("LLM_API_KEY") or os.getenv("OPENAI_API_KEY"))


def _get_vectorstore():
    global _vectorstore
    if _vectorstore is not None:
        return _vectorstore

    from langchain_chroma import Chroma
    from llm_config import embeddings

    CHROMA_DIR.mkdir(parents=True, exist_ok=True)
    _vectorstore = Chroma.from_documents(
        documents=_get_chunks(),
        embedding=embeddings,
        persist_directory=str(CHROMA_DIR),
        collection_name="inspection_knowledge",
    )
    return _vectorstore


def _keyword_search(query: str, k: int = 3) -> list[dict]:
    """Local fallback when no embedding API key is configured."""
    terms = [t for t in re.findall(r"\w+", query.lower()) if len(t) > 2]
    scored = []
    for doc in _get_chunks():
        text = doc.page_content.lower()
        score = sum(text.count(term) for term in terms) if terms else 1
        if score > 0 or not terms:
            scored.append((score, doc))
    scored.sort(key=lambda x: x[0], reverse=True)
    results = []
    for score, doc in scored[:k]:
        results.append({
            "content": doc.page_content,
            "source": doc.metadata.get("source", "unknown"),
            "title": doc.metadata.get("title", ""),
            "similarity_score": float(score),
            "retrieval_mode": "keyword_fallback",
        })
    return results


def search_inspection_knowledge(query: str, k: int = 3) -> list[dict]:
    """Retrieve relevant inspection knowledge chunks."""
    if _use_api_embeddings():
        store = _get_vectorstore()
        results = store.similarity_search_with_score(query, k=k)
        formatted = []
        for doc, score in results:
            formatted.append({
                "content": doc.page_content,
                "source": doc.metadata.get("source", "unknown"),
                "title": doc.metadata.get("title", ""),
                "similarity_score": round(float(score), 4),
                "retrieval_mode": "chroma",
            })
        return formatted
    return _keyword_search(query, k)


def reset_vectorstore() -> None:
    global _vectorstore, _chunks
    _vectorstore = None
    _chunks = None
    import shutil
    if CHROMA_DIR.exists():
        shutil.rmtree(CHROMA_DIR)

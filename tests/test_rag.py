import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "app"))

from knowledge_base import KNOWLEDGE_DIR, _load_documents, search_inspection_knowledge


def test_knowledge_documents_exist():
    docs = _load_documents()
    assert len(docs) >= 6
    sources = {d.metadata["source"] for d in docs}
    assert "battery_safety.md" in sources
    assert "return_to_home.md" in sources


def test_rag_retrieval_keyword_fallback_content():
    """Verify knowledge docs contain expected topics before embedding search."""
    docs = _load_documents()
    all_text = " ".join(d.page_content.lower() for d in docs)
    for keyword in ("battery", "return-to-home", "operator approval", "obstacle"):
        assert keyword.replace("-", " ") in all_text or keyword in all_text


def test_rag_search_returns_results():
    results = search_inspection_knowledge("battery safety critical threshold")
    assert len(results) >= 1
    assert any("battery" in r["content"].lower() for r in results)

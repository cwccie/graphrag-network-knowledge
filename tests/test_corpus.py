"""Tests for the knowledge corpus module."""

from graphrag_network_knowledge.corpus import build_corpus


def test_corpus_has_minimum_documents() -> None:
    """Corpus must contain at least 50 documents."""
    docs = build_corpus()
    assert len(docs) >= 50


def test_corpus_documents_have_required_fields() -> None:
    """Every document must have non-empty id, title, and content."""
    docs = build_corpus()
    for doc in docs:
        assert doc.doc_id, f"Document missing doc_id: {doc}"
        assert doc.title, f"Document missing title: {doc.doc_id}"
        assert doc.content, f"Document missing content: {doc.doc_id}"
        assert len(doc.content) > 50, f"Document content too short: {doc.doc_id}"


def test_corpus_doc_ids_are_unique() -> None:
    """Document IDs must be unique across the corpus."""
    docs = build_corpus()
    ids = [d.doc_id for d in docs]
    assert len(ids) == len(set(ids)), "Duplicate document IDs found"


def test_corpus_categories_are_valid() -> None:
    """All documents must have a valid category."""
    valid_categories = {
        "rfc_summary",
        "vendor_guide",
        "troubleshooting",
        "design_guide",
        "concept_overview",
    }
    docs = build_corpus()
    for doc in docs:
        assert doc.category in valid_categories, (
            f"Invalid category '{doc.category}' for doc {doc.doc_id}"
        )


def test_corpus_covers_all_categories() -> None:
    """Corpus must include documents from all five categories."""
    docs = build_corpus()
    categories = {d.category for d in docs}
    expected = {
        "rfc_summary",
        "vendor_guide",
        "troubleshooting",
        "design_guide",
        "concept_overview",
    }
    assert categories == expected, f"Missing categories: {expected - categories}"


def test_corpus_covers_key_protocols() -> None:
    """Corpus must contain documents about BGP, OSPF, MPLS, and VXLAN."""
    docs = build_corpus()
    all_tags = set()
    for doc in docs:
        all_tags.update(doc.tags)

    for protocol in ("bgp", "ospf", "mpls", "vxlan"):
        assert protocol in all_tags, f"Missing protocol coverage: {protocol}"

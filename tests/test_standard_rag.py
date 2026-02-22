"""Tests for the standard RAG baseline module."""

import pytest

from graphrag_network_knowledge.corpus import build_corpus
from graphrag_network_knowledge.standard_rag import StandardRAG


def test_build_creates_chunks() -> None:
    """Building the index should produce chunks."""
    docs = build_corpus()
    rag = StandardRAG()
    rag.build(docs)
    assert rag.chunk_count > 0
    assert rag.is_built


def test_query_before_build_raises() -> None:
    """Querying before build should raise RuntimeError."""
    rag = StandardRAG()
    with pytest.raises(RuntimeError, match="not built"):
        rag.query("test query")


def test_query_returns_results() -> None:
    """Querying should return ranked results."""
    docs = build_corpus()
    rag = StandardRAG()
    rag.build(docs)
    results = rag.query("What port does BGP use?", top_k=3)
    assert len(results) > 0
    assert results[0].rank == 1
    assert results[0].score > 0.0


def test_query_relevance_for_bgp() -> None:
    """BGP query should retrieve BGP-related chunks."""
    docs = build_corpus()
    rag = StandardRAG()
    rag.build(docs)
    results = rag.query("BGP route reflector configuration", top_k=5)
    assert len(results) > 0
    bgp_results = [r for r in results if "bgp" in r.chunk.doc_id.lower()]
    assert len(bgp_results) > 0, "BGP query should retrieve BGP documents"


def test_results_are_sorted_by_score() -> None:
    """Results should be sorted by descending score."""
    docs = build_corpus()
    rag = StandardRAG()
    rag.build(docs)
    results = rag.query("OSPF troubleshooting MTU mismatch", top_k=5)
    scores = [r.score for r in results]
    assert scores == sorted(scores, reverse=True)

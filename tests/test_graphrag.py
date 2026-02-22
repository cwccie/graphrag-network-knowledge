"""Tests for the GraphRAG module."""

import pytest

from graphrag_network_knowledge.corpus import build_corpus
from graphrag_network_knowledge.graphrag import GraphRAG


def test_build_completes() -> None:
    """GraphRAG build should complete without errors."""
    docs = build_corpus()
    grag = GraphRAG()
    grag.build(docs)
    assert grag.is_built
    assert grag.graph is not None
    assert grag.entity_index is not None


def test_query_before_build_raises() -> None:
    """Querying before build should raise RuntimeError."""
    grag = GraphRAG()
    with pytest.raises(RuntimeError, match="not built"):
        grag.query("test query")


def test_query_returns_results() -> None:
    """Querying should return graph-enhanced results."""
    docs = build_corpus()
    grag = GraphRAG()
    grag.build(docs)
    results = grag.query("BGP route reflector", top_k=5)
    assert len(results) > 0
    assert results[0].rank == 1
    assert results[0].score > 0.0


def test_entity_centric_retrieval() -> None:
    """Query mentioning known entities should use entity-centric method."""
    docs = build_corpus()
    grag = GraphRAG()
    grag.build(docs)
    results = grag.query("How does OSPF use the SPF algorithm?", top_k=5)
    methods = {r.retrieval_method for r in results}
    assert "entity-centric" in methods or "subgraph" in methods


def test_community_detection() -> None:
    """GraphRAG should detect communities in the knowledge graph."""
    docs = build_corpus()
    grag = GraphRAG()
    grag.build(docs)
    assert len(grag.communities) > 0
    for community in grag.communities:
        assert len(community.members) >= 2


def test_multi_hop_query_retrieves_multiple_docs() -> None:
    """Multi-hop query should retrieve context from multiple documents."""
    docs = build_corpus()
    grag = GraphRAG()
    grag.build(docs)
    results = grag.query(
        "How does MPLS L3VPN use BGP and LDP together?",
        top_k=5,
    )
    all_doc_ids: set[str] = set()
    for r in results:
        all_doc_ids.update(r.source_doc_ids)
    assert len(all_doc_ids) >= 2, "Multi-hop query should span multiple documents"

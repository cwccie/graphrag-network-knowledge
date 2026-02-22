"""Tests for the knowledge graph construction module."""

from graphrag_network_knowledge.corpus import build_corpus
from graphrag_network_knowledge.entities import build_entity_index
from graphrag_network_knowledge.graph import build_knowledge_graph, get_graph_stats


def test_graph_has_nodes_and_edges() -> None:
    """Knowledge graph should have nodes and edges."""
    docs = build_corpus()
    index = build_entity_index(docs)
    graph = build_knowledge_graph(index, docs)
    assert graph.number_of_nodes() > 20
    assert graph.number_of_edges() > 10


def test_graph_nodes_have_type_attribute() -> None:
    """Every node should have an entity_type attribute."""
    docs = build_corpus()
    index = build_entity_index(docs)
    graph = build_knowledge_graph(index, docs)
    for node, data in graph.nodes(data=True):
        assert "entity_type" in data, f"Node '{node}' missing entity_type"


def test_graph_edges_have_relation_type() -> None:
    """Every edge should have a relation_type attribute."""
    docs = build_corpus()
    index = build_entity_index(docs)
    graph = build_knowledge_graph(index, docs)
    for src, tgt, data in graph.edges(data=True):
        assert "relation_type" in data, (
            f"Edge '{src}' -> '{tgt}' missing relation_type"
        )


def test_graph_stats_structure() -> None:
    """get_graph_stats should return expected keys."""
    docs = build_corpus()
    index = build_entity_index(docs)
    graph = build_knowledge_graph(index, docs)
    stats = get_graph_stats(graph)
    expected_keys = {
        "nodes", "edges", "connected_components",
        "largest_component_size", "avg_degree", "density",
    }
    assert set(stats.keys()) == expected_keys


def test_bgp_tcp_dependency_edge() -> None:
    """BGP should have a depends-on edge to TCP."""
    docs = build_corpus()
    index = build_entity_index(docs)
    graph = build_knowledge_graph(index, docs)
    assert graph.has_edge("bgp", "tcp"), "Missing BGP -> TCP dependency edge"
    edge_data = graph["bgp"]["tcp"]
    assert "depends-on" in edge_data.get("relation_types", [edge_data.get("relation_type")])

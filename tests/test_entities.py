"""Tests for the entity extraction module."""

from graphrag_network_knowledge.corpus import Document, build_corpus
from graphrag_network_knowledge.entities import (
    Entity,
    EntityIndex,
    EntityType,
    build_entity_index,
    extract_entities,
)


def _make_doc(content: str, doc_id: str = "test-001") -> Document:
    return Document(
        doc_id=doc_id,
        title="Test Document",
        category="concept_overview",
        content=content,
    )


def test_extract_protocol_entities() -> None:
    """Entity extractor should find protocol names."""
    doc = _make_doc("BGP uses TCP port 179 for peer sessions.")
    entities = extract_entities(doc)
    names = {e.name for e in entities}
    assert "BGP" in names
    assert "TCP" in names


def test_extract_device_entities() -> None:
    """Entity extractor should find device types."""
    doc = _make_doc(
        "The PE router connects to the CE router via eBGP. "
        "Route reflectors reduce iBGP mesh requirements."
    )
    entities = extract_entities(doc)
    names = {e.name for e in entities}
    assert "PE-router" in names
    assert "CE-router" in names
    assert "route-reflector" in names


def test_extract_rfc_references() -> None:
    """Entity extractor should find RFC references."""
    doc = _make_doc("OSPF is defined in RFC 2328 and OSPFv3 in RFC 5340.")
    entities = extract_entities(doc)
    names = {e.name for e in entities}
    assert "RFC-2328" in names
    assert "RFC-5340" in names


def test_extract_concept_entities() -> None:
    """Entity extractor should find networking concepts."""
    doc = _make_doc(
        "Traffic engineering uses ECMP and segment routing with "
        "TI-LFA for fast reroute protection."
    )
    entities = extract_entities(doc)
    names = {e.name for e in entities}
    assert "traffic-engineering" in names
    assert "ECMP" in names
    assert "segment-routing" in names


def test_extract_commands() -> None:
    """Entity extractor should find CLI commands."""
    doc = _make_doc(
        "Verify with 'show ip bgp summary' and check neighbors "
        "with 'show ip bgp neighbors 10.1.1.1 advertised-routes'."
    )
    entities = extract_entities(doc)
    command_entities = [e for e in entities if e.entity_type == EntityType.COMMAND]
    assert len(command_entities) >= 1


def test_entity_index_operations() -> None:
    """EntityIndex should support add, get, and count operations."""
    index = EntityIndex()
    entity = Entity(
        name="BGP",
        entity_type=EntityType.PROTOCOL,
        source_doc_id="test-001",
    )
    index.add(entity)

    assert index.unique_count() == 1
    assert index.count() == 1
    assert len(index.get("bgp")) == 1
    assert len(index.get("nonexistent")) == 0


def test_build_entity_index_from_corpus() -> None:
    """Building entity index from full corpus should produce entities."""
    docs = build_corpus()
    index = build_entity_index(docs)
    assert index.unique_count() > 30, "Expected 30+ unique entities from full corpus"
    assert index.count() > index.unique_count(), "Expected multiple mentions"


def test_entity_deduplication_within_document() -> None:
    """Same entity mentioned twice in one document should appear once."""
    doc = _make_doc("BGP is a routing protocol. BGP uses TCP port 179.")
    entities = extract_entities(doc)
    bgp_entities = [e for e in entities if e.name == "BGP"]
    assert len(bgp_entities) == 1

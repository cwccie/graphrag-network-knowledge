"""Knowledge graph construction from extracted entities.

Builds a networkx graph with entity nodes and typed relationship edges
derived from co-occurrence analysis and domain-specific heuristics.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import TYPE_CHECKING

import networkx as nx

if TYPE_CHECKING:
    from graphrag_network_knowledge.corpus import Document
    from graphrag_network_knowledge.entities import EntityIndex


class RelationType(Enum):
    """Types of relationships between network entities."""

    USES_PROTOCOL = "uses-protocol"
    CONNECTS_TO = "connects-to"
    CONFIGURES = "configures"
    DEPENDS_ON = "depends-on"
    TROUBLESHOOTS = "troubleshoots"
    DEFINED_BY = "defined-by"
    IMPLEMENTS = "implements"
    CONTAINS = "contains"
    SECURES = "secures"
    MONITORS = "monitors"
    REPLACES = "replaces"
    EXTENDS = "extends"
    CO_OCCURS = "co-occurs"


@dataclass(frozen=True)
class Relationship:
    """A typed relationship between two entities."""

    source: str
    target: str
    relation_type: RelationType
    weight: float = 1.0
    source_doc_id: str = ""


# Domain heuristics for relationship inference
_PROTOCOL_DEPENDENCIES: dict[str, list[tuple[str, RelationType]]] = {
    "BGP": [
        ("TCP", RelationType.DEPENDS_ON),
        ("autonomous-system", RelationType.USES_PROTOCOL),
    ],
    "OSPF": [
        ("SPF-algorithm", RelationType.IMPLEMENTS),
        ("OSPF-LSA", RelationType.CONTAINS),
    ],
    "MPLS": [
        ("LDP", RelationType.USES_PROTOCOL),
        ("LSP", RelationType.CONTAINS),
    ],
    "VXLAN": [
        ("UDP", RelationType.DEPENDS_ON),
        ("VNI", RelationType.CONTAINS),
        ("EVPN", RelationType.USES_PROTOCOL),
    ],
    "EVPN": [
        ("BGP", RelationType.DEPENDS_ON),
        ("route-target", RelationType.USES_PROTOCOL),
    ],
    "LDP": [
        ("TCP", RelationType.DEPENDS_ON),
        ("MPLS", RelationType.CONFIGURES),
    ],
    "RSVP-TE": [
        ("MPLS", RelationType.CONFIGURES),
        ("traffic-engineering", RelationType.IMPLEMENTS),
    ],
    "segment-routing": [
        ("MPLS", RelationType.EXTENDS),
        ("SID", RelationType.CONTAINS),
    ],
    "IPsec": [
        ("IKE", RelationType.DEPENDS_ON),
        ("ESP", RelationType.CONTAINS),
    ],
    "BFD": [
        ("convergence", RelationType.IMPLEMENTS),
    ],
    "SD-WAN": [
        ("IPsec", RelationType.USES_PROTOCOL),
    ],
    "RPKI": [
        ("BGP", RelationType.SECURES),
    ],
    "SNMP": [
        ("UDP", RelationType.DEPENDS_ON),
    ],
    "NetFlow": [
        ("UDP", RelationType.DEPENDS_ON),
    ],
    "DNS": [
        ("UDP", RelationType.DEPENDS_ON),
    ],
    "NTP": [
        ("UDP", RelationType.DEPENDS_ON),
    ],
    "RADIUS": [
        ("UDP", RelationType.DEPENDS_ON),
    ],
    "TACACS+": [
        ("TCP", RelationType.DEPENDS_ON),
    ],
    "NETCONF": [
        ("SSH", RelationType.DEPENDS_ON),
        ("YANG", RelationType.USES_PROTOCOL),
    ],
    "RESTCONF": [
        ("HTTP", RelationType.DEPENDS_ON),
        ("YANG", RelationType.USES_PROTOCOL),
    ],
    "gNMI": [
        ("YANG", RelationType.USES_PROTOCOL),
    ],
}

_DEVICE_PROTOCOL_MAP: dict[str, list[tuple[str, RelationType]]] = {
    "PE-router": [
        ("MPLS", RelationType.USES_PROTOCOL),
        ("BGP", RelationType.USES_PROTOCOL),
        ("VRF", RelationType.CONTAINS),
    ],
    "CE-router": [
        ("PE-router", RelationType.CONNECTS_TO),
    ],
    "ABR": [
        ("OSPF", RelationType.USES_PROTOCOL),
        ("OSPF-LSA", RelationType.CONFIGURES),
    ],
    "ASBR": [
        ("OSPF", RelationType.USES_PROTOCOL),
        ("BGP", RelationType.USES_PROTOCOL),
    ],
    "DR": [
        ("OSPF", RelationType.USES_PROTOCOL),
    ],
    "LER": [
        ("MPLS", RelationType.USES_PROTOCOL),
    ],
    "LSR": [
        ("MPLS", RelationType.USES_PROTOCOL),
    ],
    "VTEP": [
        ("VXLAN", RelationType.USES_PROTOCOL),
        ("EVPN", RelationType.USES_PROTOCOL),
    ],
    "route-reflector": [
        ("BGP", RelationType.USES_PROTOCOL),
    ],
    "spine-switch": [
        ("spine-leaf-topology", RelationType.CONTAINS),
        ("route-reflector", RelationType.CONFIGURES),
    ],
    "leaf-switch": [
        ("spine-leaf-topology", RelationType.CONTAINS),
        ("VTEP", RelationType.CONFIGURES),
    ],
}

_TROUBLESHOOTING_LINKS: dict[str, list[str]] = {
    "MTU": ["VXLAN", "MPLS", "IPsec", "GRE", "PMTUD", "TCP"],
    "convergence": ["BFD", "OSPF", "BGP", "fast-reroute", "TI-LFA"],
    "BGP": ["autonomous-system", "AS_PATH", "LOCAL_PREF", "BGP-community"],
    "OSPF": ["LSDB", "SPF-algorithm", "DR"],
}


def build_knowledge_graph(
    entity_index: "EntityIndex",
    docs: list["Document"],
) -> nx.DiGraph:
    """Build a directed knowledge graph from entities and documents.

    Nodes represent entities with type attributes. Edges represent
    typed relationships inferred from co-occurrence, domain heuristics,
    and document structure.

    Args:
        entity_index: Index of all extracted entities.
        docs: Source documents for co-occurrence analysis.

    Returns:
        A networkx DiGraph with entity nodes and relationship edges.
    """
    graph = nx.DiGraph()

    # Add all entity nodes
    for name in entity_index.all_names():
        entities = entity_index.get(name)
        if not entities:
            continue
        primary = entities[0]
        doc_ids = list({e.source_doc_id for e in entities})
        graph.add_node(
            name,
            entity_type=primary.entity_type.value,
            doc_count=len(doc_ids),
            doc_ids=doc_ids,
        )

    # Apply domain heuristics for protocol dependencies
    relationships = _infer_domain_relationships(entity_index)

    # Add co-occurrence relationships
    relationships.extend(_infer_cooccurrence_relationships(entity_index, docs))

    # Add troubleshooting links
    relationships.extend(_infer_troubleshooting_relationships(entity_index))

    # Add all edges to graph
    for rel in relationships:
        src = rel.source.lower()
        tgt = rel.target.lower()
        if src in graph and tgt in graph and src != tgt:
            if graph.has_edge(src, tgt):
                existing = graph[src][tgt]
                existing["weight"] = existing.get("weight", 1.0) + rel.weight
                existing_types = existing.get("relation_types", [])
                if rel.relation_type.value not in existing_types:
                    existing_types.append(rel.relation_type.value)
                    existing["relation_types"] = existing_types
            else:
                graph.add_edge(
                    src,
                    tgt,
                    relation_type=rel.relation_type.value,
                    relation_types=[rel.relation_type.value],
                    weight=rel.weight,
                    source_doc_id=rel.source_doc_id,
                )

    return graph


def _infer_domain_relationships(
    entity_index: "EntityIndex",
) -> list[Relationship]:
    """Apply domain knowledge to infer protocol/device relationships."""
    relationships: list[Relationship] = []

    for source_name, targets in _PROTOCOL_DEPENDENCIES.items():
        if entity_index.get(source_name):
            for target_name, rel_type in targets:
                if entity_index.get(target_name):
                    relationships.append(
                        Relationship(
                            source=source_name,
                            target=target_name,
                            relation_type=rel_type,
                            weight=2.0,
                        )
                    )

    for device_name, targets in _DEVICE_PROTOCOL_MAP.items():
        if entity_index.get(device_name):
            for target_name, rel_type in targets:
                if entity_index.get(target_name):
                    relationships.append(
                        Relationship(
                            source=device_name,
                            target=target_name,
                            relation_type=rel_type,
                            weight=2.0,
                        )
                    )

    return relationships


def _infer_cooccurrence_relationships(
    entity_index: "EntityIndex",
    docs: list["Document"],
) -> list[Relationship]:
    """Infer relationships from entity co-occurrence within documents."""
    relationships: list[Relationship] = []

    # Build doc -> entities map
    doc_entities: dict[str, list[str]] = {}
    for name in entity_index.all_names():
        for entity in entity_index.get(name):
            doc_id = entity.source_doc_id
            if doc_id not in doc_entities:
                doc_entities[doc_id] = []
            if name not in doc_entities[doc_id]:
                doc_entities[doc_id].append(name)

    # Find co-occurring entity pairs
    pair_counts: dict[tuple[str, str], int] = {}
    pair_docs: dict[tuple[str, str], str] = {}
    for doc_id, names in doc_entities.items():
        for i, name_a in enumerate(names):
            for name_b in names[i + 1 :]:
                pair = (min(name_a, name_b), max(name_a, name_b))
                pair_counts[pair] = pair_counts.get(pair, 0) + 1
                pair_docs[pair] = doc_id

    # Create co-occurrence edges for pairs appearing in 2+ documents
    for (name_a, name_b), count in pair_counts.items():
        if count >= 2:
            relationships.append(
                Relationship(
                    source=name_a,
                    target=name_b,
                    relation_type=RelationType.CO_OCCURS,
                    weight=float(count),
                    source_doc_id=pair_docs[(name_a, name_b)],
                )
            )

    return relationships


def _infer_troubleshooting_relationships(
    entity_index: "EntityIndex",
) -> list[Relationship]:
    """Create troubleshooting relationships between related concepts."""
    relationships: list[Relationship] = []

    for source, targets in _TROUBLESHOOTING_LINKS.items():
        if entity_index.get(source):
            for target in targets:
                if entity_index.get(target):
                    relationships.append(
                        Relationship(
                            source=source,
                            target=target,
                            relation_type=RelationType.TROUBLESHOOTS,
                            weight=1.5,
                        )
                    )

    return relationships


def get_graph_stats(graph: nx.DiGraph) -> dict[str, int | float]:
    """Compute summary statistics for the knowledge graph."""
    undirected = graph.to_undirected()
    components = list(nx.connected_components(undirected))
    return {
        "nodes": graph.number_of_nodes(),
        "edges": graph.number_of_edges(),
        "connected_components": len(components),
        "largest_component_size": max(len(c) for c in components) if components else 0,
        "avg_degree": (
            sum(d for _, d in graph.degree()) / graph.number_of_nodes()
            if graph.number_of_nodes() > 0
            else 0.0
        ),
        "density": nx.density(graph),
    }

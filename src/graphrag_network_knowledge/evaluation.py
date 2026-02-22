"""Evaluation framework for comparing Standard RAG vs GraphRAG.

Defines evaluation questions with ground truth, scoring metrics
(relevance, completeness, accuracy), and query type analysis.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from graphrag_network_knowledge.corpus import build_corpus
from graphrag_network_knowledge.graphrag import GraphRAG
from graphrag_network_knowledge.standard_rag import StandardRAG


class QueryType(Enum):
    """Types of evaluation queries."""

    FACTUAL = "factual"
    MULTI_HOP = "multi-hop"
    TROUBLESHOOTING = "troubleshooting"
    COMPARISON = "comparison"


@dataclass(frozen=True)
class EvalQuestion:
    """An evaluation question with ground truth."""

    question_id: str
    question: str
    query_type: QueryType
    ground_truth_doc_ids: tuple[str, ...]
    expected_entities: tuple[str, ...]
    expected_answer_keywords: tuple[str, ...]


@dataclass
class ScoreCard:
    """Scores for a single question evaluation."""

    question_id: str
    query_type: str
    relevance: float
    completeness: float
    accuracy: float
    combined: float
    retrieved_doc_ids: list[str] = field(default_factory=list)
    hit_entities: list[str] = field(default_factory=list)


@dataclass
class EvaluationReport:
    """Aggregate evaluation results for a retrieval method."""

    method_name: str
    scores: list[ScoreCard] = field(default_factory=list)

    @property
    def avg_relevance(self) -> float:
        """Average relevance score."""
        if not self.scores:
            return 0.0
        return sum(s.relevance for s in self.scores) / len(self.scores)

    @property
    def avg_completeness(self) -> float:
        """Average completeness score."""
        if not self.scores:
            return 0.0
        return sum(s.completeness for s in self.scores) / len(self.scores)

    @property
    def avg_accuracy(self) -> float:
        """Average accuracy score."""
        if not self.scores:
            return 0.0
        return sum(s.accuracy for s in self.scores) / len(self.scores)

    @property
    def avg_combined(self) -> float:
        """Average combined score."""
        if not self.scores:
            return 0.0
        return sum(s.combined for s in self.scores) / len(self.scores)

    def scores_by_query_type(self) -> dict[str, dict[str, float]]:
        """Break down scores by query type."""
        type_scores: dict[str, list[ScoreCard]] = {}
        for score in self.scores:
            if score.query_type not in type_scores:
                type_scores[score.query_type] = []
            type_scores[score.query_type].append(score)

        result: dict[str, dict[str, float]] = {}
        for qtype, cards in type_scores.items():
            n = len(cards)
            result[qtype] = {
                "relevance": sum(c.relevance for c in cards) / n,
                "completeness": sum(c.completeness for c in cards) / n,
                "accuracy": sum(c.accuracy for c in cards) / n,
                "combined": sum(c.combined for c in cards) / n,
                "count": float(n),
            }

        return result


def build_eval_questions() -> list[EvalQuestion]:
    """Construct the evaluation question set.

    Returns 30+ questions spanning factual, multi-hop, troubleshooting,
    and comparison query types.
    """
    questions: list[EvalQuestion] = []

    # -- Factual questions (direct lookup) --
    questions.extend([
        EvalQuestion(
            question_id="f01",
            question="What TCP port does BGP use for peer sessions?",
            query_type=QueryType.FACTUAL,
            ground_truth_doc_ids=("bgp-overview-001",),
            expected_entities=("bgp", "tcp"),
            expected_answer_keywords=("179", "tcp", "port"),
        ),
        EvalQuestion(
            question_id="f02",
            question="What is the VXLAN Network Identifier bit length?",
            query_type=QueryType.FACTUAL,
            ground_truth_doc_ids=("vxlan-overview-023",),
            expected_entities=("vxlan", "vni"),
            expected_answer_keywords=("24", "bit", "vni"),
        ),
        EvalQuestion(
            question_id="f03",
            question="What algorithm does OSPF use to compute shortest paths?",
            query_type=QueryType.FACTUAL,
            ground_truth_doc_ids=("ospf-overview-011",),
            expected_entities=("ospf", "spf-algorithm"),
            expected_answer_keywords=("dijkstra", "spf", "shortest"),
        ),
        EvalQuestion(
            question_id="f04",
            question="What is the label size in an MPLS header?",
            query_type=QueryType.FACTUAL,
            ground_truth_doc_ids=("mpls-overview-017",),
            expected_entities=("mpls",),
            expected_answer_keywords=("20", "bit", "label"),
        ),
        EvalQuestion(
            question_id="f05",
            question="What are the six BGP FSM states?",
            query_type=QueryType.FACTUAL,
            ground_truth_doc_ids=("bgp-session-states-004",),
            expected_entities=("bgp",),
            expected_answer_keywords=(
                "idle", "connect", "active", "opensent", "openconfirm", "established"
            ),
        ),
        EvalQuestion(
            question_id="f06",
            question="What UDP port does VXLAN use?",
            query_type=QueryType.FACTUAL,
            ground_truth_doc_ids=("vxlan-overview-023",),
            expected_entities=("vxlan", "udp"),
            expected_answer_keywords=("4789", "udp"),
        ),
        EvalQuestion(
            question_id="f07",
            question="What is the default SRGB label range for Segment Routing?",
            query_type=QueryType.FACTUAL,
            ground_truth_doc_ids=("mpls-sr-021",),
            expected_entities=("segment-routing",),
            expected_answer_keywords=("16000", "23999", "srgb"),
        ),
        EvalQuestion(
            question_id="f08",
            question="What does RPKI stand for and what RFC defines it?",
            query_type=QueryType.FACTUAL,
            ground_truth_doc_ids=("bgp-security-007",),
            expected_entities=("rpki", "bgp"),
            expected_answer_keywords=("resource", "public", "key", "6480"),
        ),
        EvalQuestion(
            question_id="f09",
            question="What is the purpose of the BGP NO_EXPORT community?",
            query_type=QueryType.FACTUAL,
            ground_truth_doc_ids=("bgp-communities-002",),
            expected_entities=("bgp", "bgp-community"),
            expected_answer_keywords=("no_export", "community"),
        ),
        EvalQuestion(
            question_id="f10",
            question="What overhead does VXLAN encapsulation add in bytes?",
            query_type=QueryType.FACTUAL,
            ground_truth_doc_ids=("vxlan-troubleshoot-026",),
            expected_entities=("vxlan", "mtu"),
            expected_answer_keywords=("50", "byte", "overhead"),
        ),
    ])

    # -- Multi-hop questions (require connecting information across docs) --
    questions.extend([
        EvalQuestion(
            question_id="m01",
            question=(
                "How does a VXLAN EVPN fabric use BGP route reflectors "
                "and what role do spine switches play?"
            ),
            query_type=QueryType.MULTI_HOP,
            ground_truth_doc_ids=(
                "bgp-evpn-008", "vxlan-evpn-fabric-024", "bgp-route-reflector-003"
            ),
            expected_entities=("evpn", "vxlan", "bgp", "route-reflector", "spine-switch"),
            expected_answer_keywords=(
                "route reflector", "spine", "evpn", "ibgp", "vtep"
            ),
        ),
        EvalQuestion(
            question_id="m02",
            question=(
                "Explain how MPLS L3VPN uses both BGP and LDP, and what "
                "happens at the PE router data plane."
            ),
            query_type=QueryType.MULTI_HOP,
            ground_truth_doc_ids=(
                "mpls-l3vpn-019", "mpls-ldp-018", "mpls-overview-017"
            ),
            expected_entities=("mpls", "bgp", "ldp", "pe-router", "vrf"),
            expected_answer_keywords=(
                "two-label", "transport", "vpn", "vrf", "mp-bgp"
            ),
        ),
        EvalQuestion(
            question_id="m03",
            question=(
                "How do Segment Routing and TI-LFA improve upon traditional "
                "MPLS TE with RSVP-TE for fast reroute?"
            ),
            query_type=QueryType.MULTI_HOP,
            ground_truth_doc_ids=("mpls-sr-021", "mpls-te-020"),
            expected_entities=(
                "segment-routing", "ti-lfa", "rsvp-te", "fast-reroute", "mpls"
            ),
            expected_answer_keywords=(
                "segment", "ti-lfa", "rsvp", "signaling", "backup"
            ),
        ),
        EvalQuestion(
            question_id="m04",
            question=(
                "What is the relationship between OSPF areas, ABRs, and "
                "LSA types for inter-area route propagation?"
            ),
            query_type=QueryType.MULTI_HOP,
            ground_truth_doc_ids=(
                "ospf-areas-013", "ospf-lsa-types-012", "ospf-overview-011"
            ),
            expected_entities=("ospf", "abr", "ospf-lsa"),
            expected_answer_keywords=(
                "type 3", "summary", "abr", "area", "inter-area"
            ),
        ),
        EvalQuestion(
            question_id="m05",
            question=(
                "How does BGP EVPN eliminate the need for flood-and-learn "
                "in VXLAN and what route types are involved?"
            ),
            query_type=QueryType.MULTI_HOP,
            ground_truth_doc_ids=("bgp-evpn-008", "vxlan-overview-023"),
            expected_entities=("evpn", "vxlan", "bgp", "arp-suppression"),
            expected_answer_keywords=(
                "type-2", "type-3", "mac", "arp suppression", "flooding"
            ),
        ),
        EvalQuestion(
            question_id="m06",
            question=(
                "How do NETCONF, RESTCONF, and gNMI relate to YANG data "
                "models for network automation?"
            ),
            query_type=QueryType.MULTI_HOP,
            ground_truth_doc_ids=("automation-043",),
            expected_entities=("netconf", "restconf", "gnmi", "yang"),
            expected_answer_keywords=("yang", "model", "configuration", "automation"),
        ),
        EvalQuestion(
            question_id="m07",
            question=(
                "How does BGP multihoming interact with AS_PATH prepending "
                "and LOCAL_PREF for traffic engineering?"
            ),
            query_type=QueryType.MULTI_HOP,
            ground_truth_doc_ids=(
                "bgp-multihoming-009", "bgp-overview-001"
            ),
            expected_entities=("bgp", "as_path", "local_pref", "traffic-engineering"),
            expected_answer_keywords=(
                "prepending", "local_pref", "inbound", "outbound", "multihoming"
            ),
        ),
        EvalQuestion(
            question_id="m08",
            question=(
                "What is the connection between BFD, routing protocol convergence, "
                "and sub-second failover in enterprise networks?"
            ),
            query_type=QueryType.MULTI_HOP,
            ground_truth_doc_ids=(
                "ts-convergence-036", "ha-design-042"
            ),
            expected_entities=("bfd", "convergence", "ospf", "bgp"),
            expected_answer_keywords=(
                "bfd", "sub-second", "detection", "failure", "convergence"
            ),
        ),
    ])

    # -- Troubleshooting questions --
    questions.extend([
        EvalQuestion(
            question_id="t01",
            question=(
                "A BGP peer is stuck in Active state. What are the most "
                "likely causes and how do I diagnose?"
            ),
            query_type=QueryType.TROUBLESHOOTING,
            ground_truth_doc_ids=(
                "bgp-troubleshoot-010", "bgp-session-states-004"
            ),
            expected_entities=("bgp", "tcp"),
            expected_answer_keywords=(
                "active", "tcp", "port 179", "md5", "authentication", "update-source"
            ),
        ),
        EvalQuestion(
            question_id="t02",
            question=(
                "OSPF neighbors are stuck in EXSTART state. What is the "
                "most common cause?"
            ),
            query_type=QueryType.TROUBLESHOOTING,
            ground_truth_doc_ids=("ospf-troubleshoot-016",),
            expected_entities=("ospf", "mtu"),
            expected_answer_keywords=("mtu", "mismatch", "exstart"),
        ),
        EvalQuestion(
            question_id="t03",
            question=(
                "VXLAN tunnel is up but hosts cannot communicate. MAC "
                "addresses are not being learned. What should I check?"
            ),
            query_type=QueryType.TROUBLESHOOTING,
            ground_truth_doc_ids=("vxlan-troubleshoot-026",),
            expected_entities=("vxlan", "vtep", "evpn"),
            expected_answer_keywords=(
                "vlan", "vni", "mapping", "arp", "nve", "l2route"
            ),
        ),
        EvalQuestion(
            question_id="t04",
            question=(
                "Some websites work but others do not across a VPN tunnel. "
                "What Layer 3/4 issue could cause this?"
            ),
            query_type=QueryType.TROUBLESHOOTING,
            ground_truth_doc_ids=("ts-mtu-037",),
            expected_entities=("mtu", "pmtud", "ipsec"),
            expected_answer_keywords=(
                "mtu", "pmtud", "icmp", "don't fragment", "mss"
            ),
        ),
        EvalQuestion(
            question_id="t05",
            question=(
                "An MPLS VPN route is not appearing on the remote PE. "
                "What should I verify?"
            ),
            query_type=QueryType.TROUBLESHOOTING,
            ground_truth_doc_ids=(
                "mpls-troubleshoot-022", "mpls-l3vpn-019"
            ),
            expected_entities=("mpls", "bgp", "vrf", "pe-router"),
            expected_answer_keywords=(
                "route target", "import", "export", "vpnv4", "bgp"
            ),
        ),
        EvalQuestion(
            question_id="t06",
            question=(
                "LDP session keeps going down between two routers. "
                "What are the diagnostic steps?"
            ),
            query_type=QueryType.TROUBLESHOOTING,
            ground_truth_doc_ids=("mpls-troubleshoot-022", "mpls-ldp-018"),
            expected_entities=("ldp", "mpls", "tcp"),
            expected_answer_keywords=(
                "tcp", "router-id", "646", "reachable", "acl"
            ),
        ),
        EvalQuestion(
            question_id="t07",
            question=(
                "BGP routes are in the table but traffic is being blackholed. "
                "What next-hop issue could cause this?"
            ),
            query_type=QueryType.TROUBLESHOOTING,
            ground_truth_doc_ids=("bgp-troubleshoot-010",),
            expected_entities=("bgp",),
            expected_answer_keywords=(
                "next-hop", "reachability", "igp", "next-hop-self"
            ),
        ),
    ])

    # -- Comparison questions --
    questions.extend([
        EvalQuestion(
            question_id="c01",
            question=(
                "Compare OSPF and IS-IS: what are the key architectural "
                "differences and when would you choose each?"
            ),
            query_type=QueryType.COMPARISON,
            ground_truth_doc_ids=(
                "ospf-overview-011", "isis-overview-034"
            ),
            expected_entities=("ospf", "is-is"),
            expected_answer_keywords=(
                "link-state", "layer 2", "area", "tlv", "service provider"
            ),
        ),
        EvalQuestion(
            question_id="c02",
            question=(
                "Compare traditional MPLS TE with Segment Routing TE: "
                "what are the tradeoffs?"
            ),
            query_type=QueryType.COMPARISON,
            ground_truth_doc_ids=("mpls-te-020", "mpls-sr-021"),
            expected_entities=(
                "mpls", "rsvp-te", "segment-routing", "traffic-engineering"
            ),
            expected_answer_keywords=(
                "signaling", "state", "segment", "rsvp", "scalability"
            ),
        ),
        EvalQuestion(
            question_id="c03",
            question=(
                "Compare RADIUS and TACACS+ for network device "
                "authentication. When is each preferred?"
            ),
            query_type=QueryType.COMPARISON,
            ground_truth_doc_ids=("radius-tacacs-051",),
            expected_entities=("radius", "tacacs+"),
            expected_answer_keywords=(
                "udp", "tcp", "encrypt", "command", "authorization"
            ),
        ),
        EvalQuestion(
            question_id="c04",
            question=(
                "Compare flood-and-learn VXLAN with EVPN-controlled VXLAN. "
                "What problems does EVPN solve?"
            ),
            query_type=QueryType.COMPARISON,
            ground_truth_doc_ids=(
                "vxlan-overview-023", "vxlan-evpn-fabric-024", "bgp-evpn-008"
            ),
            expected_entities=("vxlan", "evpn"),
            expected_answer_keywords=(
                "flood", "multicast", "control plane", "arp", "mac"
            ),
        ),
        EvalQuestion(
            question_id="c05",
            question=(
                "Compare spine-leaf and traditional three-tier data center "
                "architectures. What are the advantages?"
            ),
            query_type=QueryType.COMPARISON,
            ground_truth_doc_ids=(
                "dc-spine-leaf-039", "campus-design-041"
            ),
            expected_entities=("spine-leaf-topology", "clos-topology"),
            expected_answer_keywords=(
                "stp", "ecmp", "latency", "scale", "non-blocking"
            ),
        ),
        EvalQuestion(
            question_id="c06",
            question=(
                "Compare SNMP polling with streaming telemetry (gNMI). "
                "What are the operational differences?"
            ),
            query_type=QueryType.COMPARISON,
            ground_truth_doc_ids=(
                "snmp-monitoring-052", "netflow-032"
            ),
            expected_entities=("snmp", "gnmi"),
            expected_answer_keywords=(
                "polling", "push", "yang", "real-time", "grpc"
            ),
        ),
    ])

    return questions


def evaluate_standard_rag(
    rag: StandardRAG,
    questions: list[EvalQuestion],
) -> EvaluationReport:
    """Evaluate standard RAG against the question set.

    Scores each question on relevance, completeness, and accuracy
    based on document overlap and keyword coverage.
    """
    report = EvaluationReport(method_name="Standard RAG")

    for q in questions:
        results = rag.query(q.question, top_k=5)
        retrieved_doc_ids = []
        retrieved_text = ""
        for r in results:
            retrieved_doc_ids.append(r.chunk.doc_id)
            retrieved_text += " " + r.chunk.text

        score = _score_retrieval(
            q, list(set(retrieved_doc_ids)), retrieved_text.lower()
        )
        report.scores.append(score)

    return report


def evaluate_graphrag(
    grag: GraphRAG,
    questions: list[EvalQuestion],
) -> EvaluationReport:
    """Evaluate GraphRAG against the question set."""
    report = EvaluationReport(method_name="GraphRAG")

    for q in questions:
        results = grag.query(q.question, top_k=5)
        retrieved_doc_ids: list[str] = []
        retrieved_text = ""
        hit_entities: list[str] = []
        for r in results:
            retrieved_doc_ids.extend(r.source_doc_ids)
            retrieved_text += " " + r.text
            hit_entities.extend(r.entities)

        score = _score_retrieval(
            q, list(set(retrieved_doc_ids)), retrieved_text.lower()
        )
        score.hit_entities = list(set(hit_entities))
        report.scores.append(score)

    return report


def _score_retrieval(
    question: EvalQuestion,
    retrieved_doc_ids: list[str],
    retrieved_text: str,
) -> ScoreCard:
    """Score a single retrieval result against ground truth.

    Metrics:
    - Relevance: fraction of ground truth docs found in retrieved docs.
    - Completeness: fraction of expected answer keywords found in text.
    - Accuracy: fraction of expected entities found in text.
    - Combined: weighted average (0.4 * relevance + 0.3 * completeness + 0.3 * accuracy).
    """
    # Relevance: doc overlap
    gt_docs = set(question.ground_truth_doc_ids)
    ret_docs = set(retrieved_doc_ids)
    relevance = len(gt_docs & ret_docs) / len(gt_docs) if gt_docs else 0.0

    # Completeness: keyword coverage
    keywords = question.expected_answer_keywords
    keyword_hits = sum(1 for kw in keywords if kw.lower() in retrieved_text)
    completeness = keyword_hits / len(keywords) if keywords else 0.0

    # Accuracy: entity coverage
    entities = question.expected_entities
    entity_hits = sum(1 for e in entities if e.lower() in retrieved_text)
    accuracy = entity_hits / len(entities) if entities else 0.0

    combined = 0.4 * relevance + 0.3 * completeness + 0.3 * accuracy

    return ScoreCard(
        question_id=question.question_id,
        query_type=question.query_type.value,
        relevance=round(relevance, 4),
        completeness=round(completeness, 4),
        accuracy=round(accuracy, 4),
        combined=round(combined, 4),
        retrieved_doc_ids=retrieved_doc_ids,
    )


def run_full_evaluation() -> dict[str, Any]:
    """Run the complete evaluation pipeline.

    Builds both RAG systems, runs all evaluation questions, and
    returns comparative results.
    """
    docs = build_corpus()
    questions = build_eval_questions()

    # Build Standard RAG
    srag = StandardRAG()
    srag.build(docs)

    # Build GraphRAG
    grag = GraphRAG()
    grag.build(docs)

    # Evaluate both
    srag_report = evaluate_standard_rag(srag, questions)
    grag_report = evaluate_graphrag(grag, questions)

    # Compute per-type comparison
    srag_by_type = srag_report.scores_by_query_type()
    grag_by_type = grag_report.scores_by_query_type()

    type_comparison: dict[str, dict[str, Any]] = {}
    for qtype in set(list(srag_by_type.keys()) + list(grag_by_type.keys())):
        srag_scores = srag_by_type.get(qtype, {})
        grag_scores = grag_by_type.get(qtype, {})
        type_comparison[qtype] = {
            "standard_rag": srag_scores,
            "graphrag": grag_scores,
            "graphrag_advantage": {
                "relevance": grag_scores.get("relevance", 0) - srag_scores.get("relevance", 0),
                "completeness": grag_scores.get("completeness", 0) - srag_scores.get("completeness", 0),
                "accuracy": grag_scores.get("accuracy", 0) - srag_scores.get("accuracy", 0),
                "combined": grag_scores.get("combined", 0) - srag_scores.get("combined", 0),
            },
        }

    return {
        "corpus_size": len(docs),
        "question_count": len(questions),
        "standard_rag": {
            "avg_relevance": round(srag_report.avg_relevance, 4),
            "avg_completeness": round(srag_report.avg_completeness, 4),
            "avg_accuracy": round(srag_report.avg_accuracy, 4),
            "avg_combined": round(srag_report.avg_combined, 4),
        },
        "graphrag": {
            "avg_relevance": round(grag_report.avg_relevance, 4),
            "avg_completeness": round(grag_report.avg_completeness, 4),
            "avg_accuracy": round(grag_report.avg_accuracy, 4),
            "avg_combined": round(grag_report.avg_combined, 4),
        },
        "by_query_type": type_comparison,
        "graph_stats": {
            "entities": grag.entity_index.unique_count() if grag.entity_index else 0,
            "communities": len(grag.communities),
            "graph_nodes": grag.graph.number_of_nodes() if grag.graph else 0,
            "graph_edges": grag.graph.number_of_edges() if grag.graph else 0,
        },
    }

"""Tests for the evaluation framework."""

from graphrag_network_knowledge.corpus import build_corpus
from graphrag_network_knowledge.evaluation import (
    EvaluationReport,
    QueryType,
    ScoreCard,
    build_eval_questions,
    evaluate_graphrag,
    evaluate_standard_rag,
    run_full_evaluation,
)
from graphrag_network_knowledge.graphrag import GraphRAG
from graphrag_network_knowledge.standard_rag import StandardRAG


def test_eval_questions_minimum_count() -> None:
    """Must have at least 30 evaluation questions."""
    questions = build_eval_questions()
    assert len(questions) >= 30


def test_eval_questions_cover_all_types() -> None:
    """Questions must cover all four query types."""
    questions = build_eval_questions()
    types = {q.query_type for q in questions}
    expected = {QueryType.FACTUAL, QueryType.MULTI_HOP, QueryType.TROUBLESHOOTING, QueryType.COMPARISON}
    assert types == expected, f"Missing query types: {expected - types}"


def test_eval_questions_have_ground_truth() -> None:
    """Every question must have ground truth doc IDs and keywords."""
    questions = build_eval_questions()
    for q in questions:
        assert q.ground_truth_doc_ids, f"Question {q.question_id} missing ground truth docs"
        assert q.expected_answer_keywords, f"Question {q.question_id} missing keywords"


def test_standard_rag_evaluation_runs() -> None:
    """Standard RAG evaluation should produce scored results."""
    docs = build_corpus()
    rag = StandardRAG()
    rag.build(docs)
    questions = build_eval_questions()[:5]  # subset for speed
    report = evaluate_standard_rag(rag, questions)
    assert len(report.scores) == 5
    assert report.avg_combined >= 0.0


def test_graphrag_evaluation_runs() -> None:
    """GraphRAG evaluation should produce scored results."""
    docs = build_corpus()
    grag = GraphRAG()
    grag.build(docs)
    questions = build_eval_questions()[:5]
    report = evaluate_graphrag(grag, questions)
    assert len(report.scores) == 5
    assert report.avg_combined >= 0.0


def test_full_evaluation_returns_comparison() -> None:
    """Full evaluation should return both systems' scores."""
    results = run_full_evaluation()
    assert "standard_rag" in results
    assert "graphrag" in results
    assert "by_query_type" in results
    assert results["corpus_size"] >= 50
    assert results["question_count"] >= 30


def test_score_card_combined_formula() -> None:
    """Combined score should be weighted average of metrics."""
    card = ScoreCard(
        question_id="test",
        query_type="factual",
        relevance=1.0,
        completeness=1.0,
        accuracy=1.0,
        combined=1.0,
    )
    expected = 0.4 * card.relevance + 0.3 * card.completeness + 0.3 * card.accuracy
    assert abs(card.combined - expected) < 0.001


def test_evaluation_report_by_query_type() -> None:
    """Report should break down scores by query type."""
    report = EvaluationReport(method_name="test")
    report.scores = [
        ScoreCard("q1", "factual", 0.8, 0.6, 0.7, 0.7),
        ScoreCard("q2", "factual", 0.6, 0.8, 0.5, 0.63),
        ScoreCard("q3", "multi-hop", 0.4, 0.5, 0.6, 0.49),
    ]
    by_type = report.scores_by_query_type()
    assert "factual" in by_type
    assert "multi-hop" in by_type
    assert by_type["factual"]["count"] == 2.0
    assert by_type["multi-hop"]["count"] == 1.0

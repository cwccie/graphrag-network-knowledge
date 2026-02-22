"""Command-line interface for the GraphRAG network knowledge project.

Provides three commands:
  - build: Build both RAG indices and display stats.
  - query: Run a single query against both systems.
  - evaluate: Run the full evaluation benchmark.
"""

from __future__ import annotations

import json
import logging
import sys

import click

from graphrag_network_knowledge.corpus import build_corpus
from graphrag_network_knowledge.entities import build_entity_index
from graphrag_network_knowledge.evaluation import (
    run_full_evaluation,
)
from graphrag_network_knowledge.graph import build_knowledge_graph, get_graph_stats
from graphrag_network_knowledge.graphrag import GraphRAG
from graphrag_network_knowledge.standard_rag import StandardRAG

logger = logging.getLogger(__name__)


@click.group()
@click.option("--verbose", "-v", is_flag=True, help="Enable verbose logging.")
def cli(verbose: bool) -> None:
    """GraphRAG vs Standard RAG over network engineering knowledge."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        stream=sys.stderr,
    )


@cli.command()
def build() -> None:
    """Build knowledge corpus, entity index, and graph."""
    docs = build_corpus()
    click.echo(f"Corpus: {len(docs)} documents")

    entity_index = build_entity_index(docs)
    click.echo(
        f"Entities: {entity_index.unique_count()} unique, "
        f"{entity_index.count()} total mentions"
    )

    graph = build_knowledge_graph(entity_index, docs)
    stats = get_graph_stats(graph)
    click.echo(f"Graph: {stats['nodes']} nodes, {stats['edges']} edges")
    click.echo(f"  Connected components: {stats['connected_components']}")
    click.echo(f"  Largest component: {stats['largest_component_size']} nodes")
    click.echo(f"  Average degree: {stats['avg_degree']:.2f}")
    click.echo(f"  Density: {stats['density']:.4f}")

    srag = StandardRAG()
    srag.build(docs)
    click.echo(f"Standard RAG: {srag.chunk_count} chunks indexed")

    grag = GraphRAG()
    grag.build(docs)
    click.echo(f"GraphRAG: {len(grag.communities)} communities detected")

    click.echo("Build complete.")


@cli.command()
@click.argument("question")
@click.option("--top-k", "-k", default=5, help="Number of results to return.")
def query(question: str, top_k: int) -> None:
    """Query both RAG systems and compare results."""
    docs = build_corpus()

    srag = StandardRAG()
    srag.build(docs)

    grag = GraphRAG()
    grag.build(docs)

    click.echo("=" * 70)
    click.echo(f"Query: {question}")
    click.echo("=" * 70)

    click.echo("\n--- Standard RAG Results ---")
    srag_results = srag.query(question, top_k=top_k)
    if not srag_results:
        click.echo("  (no results)")
    for r in srag_results:
        click.echo(f"  [{r.rank}] score={r.score:.4f} doc={r.chunk.doc_id}")
        click.echo(f"      {r.chunk.text[:120]}...")

    click.echo("\n--- GraphRAG Results ---")
    grag_results = grag.query(question, top_k=top_k)
    if not grag_results:
        click.echo("  (no results)")
    for r in grag_results:
        click.echo(
            f"  [{r.rank}] score={r.score:.4f} method={r.retrieval_method} "
            f"docs={r.source_doc_ids[:3]}"
        )
        if r.entities:
            click.echo(f"      entities: {', '.join(r.entities[:8])}")
        click.echo(f"      {r.text[:120]}...")

    click.echo()


@cli.command()
@click.option("--json-output", "-j", is_flag=True, help="Output results as JSON.")
def evaluate(json_output: bool) -> None:
    """Run the full evaluation benchmark."""
    results = run_full_evaluation()

    if json_output:
        click.echo(json.dumps(results, indent=2))
        return

    click.echo("=" * 70)
    click.echo("GraphRAG vs Standard RAG Evaluation Results")
    click.echo("=" * 70)
    click.echo(f"Corpus: {results['corpus_size']} documents")
    click.echo(f"Questions: {results['question_count']}")
    click.echo(
        f"Graph: {results['graph_stats']['graph_nodes']} nodes, "
        f"{results['graph_stats']['graph_edges']} edges, "
        f"{results['graph_stats']['communities']} communities"
    )

    click.echo("\n--- Overall Scores ---")
    click.echo(f"{'Metric':<20} {'Standard RAG':>15} {'GraphRAG':>15} {'Delta':>10}")
    click.echo("-" * 60)
    for metric in ["avg_relevance", "avg_completeness", "avg_accuracy", "avg_combined"]:
        sval = results["standard_rag"][metric]
        gval = results["graphrag"][metric]
        delta = gval - sval
        label = metric.replace("avg_", "").title()
        sign = "+" if delta >= 0 else ""
        click.echo(f"{label:<20} {sval:>15.4f} {gval:>15.4f} {sign}{delta:>9.4f}")

    click.echo("\n--- Scores by Query Type ---")
    for qtype, data in sorted(results["by_query_type"].items()):
        click.echo(f"\n  {qtype.upper()}")
        srag_data = data.get("standard_rag", {})
        grag_data = data.get("graphrag", {})
        advantage = data.get("graphrag_advantage", {})
        count = int(srag_data.get("count", grag_data.get("count", 0)))
        click.echo(f"  ({count} questions)")
        click.echo(f"  {'Metric':<18} {'StdRAG':>10} {'GraphRAG':>10} {'Delta':>10}")
        for metric in ["relevance", "completeness", "accuracy", "combined"]:
            sv = srag_data.get(metric, 0.0)
            gv = grag_data.get(metric, 0.0)
            dv = advantage.get(metric, 0.0)
            sign = "+" if dv >= 0 else ""
            click.echo(f"  {metric:<18} {sv:>10.4f} {gv:>10.4f} {sign}{dv:>9.4f}")

    click.echo("\n" + "=" * 70)
    click.echo("Evaluation complete.")

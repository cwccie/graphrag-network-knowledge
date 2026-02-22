"""Tests for the CLI module."""

from click.testing import CliRunner

from graphrag_network_knowledge.cli import cli


def test_cli_build_command() -> None:
    """Build command should complete without errors."""
    runner = CliRunner()
    result = runner.invoke(cli, ["build"])
    assert result.exit_code == 0, f"Build failed: {result.output}"
    assert "Build complete" in result.output


def test_cli_query_command() -> None:
    """Query command should return results."""
    runner = CliRunner()
    result = runner.invoke(cli, ["query", "What port does BGP use?"])
    assert result.exit_code == 0, f"Query failed: {result.output}"
    assert "Standard RAG Results" in result.output
    assert "GraphRAG Results" in result.output


def test_cli_evaluate_command() -> None:
    """Evaluate command should produce comparison output."""
    runner = CliRunner()
    result = runner.invoke(cli, ["evaluate"])
    assert result.exit_code == 0, f"Evaluate failed: {result.output}"
    assert "Evaluation complete" in result.output
    assert "Standard RAG" in result.output
    assert "GraphRAG" in result.output


def test_cli_evaluate_json_output() -> None:
    """Evaluate with --json-output should produce valid JSON."""
    import json

    runner = CliRunner()
    result = runner.invoke(cli, ["evaluate", "--json-output"])
    assert result.exit_code == 0, f"Evaluate JSON failed: {result.output}"
    data = json.loads(result.output)
    assert "standard_rag" in data
    assert "graphrag" in data

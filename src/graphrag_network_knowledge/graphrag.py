"""GraphRAG implementation for network knowledge retrieval.

Extends standard RAG with graph-based retrieval strategies:
entity-centric search, community detection, hierarchical
summarization, and subgraph retrieval.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import networkx as nx
import numpy as np
from numpy.typing import NDArray
from sklearn.feature_extraction.text import TfidfVectorizer

from graphrag_network_knowledge.corpus import Document
from graphrag_network_knowledge.entities import EntityIndex
from graphrag_network_knowledge.graph import build_knowledge_graph


@dataclass
class GraphRetrievalResult:
    """Result from graph-based retrieval."""

    text: str
    score: float
    rank: int
    source_doc_ids: list[str] = field(default_factory=list)
    entities: list[str] = field(default_factory=list)
    retrieval_method: str = ""


@dataclass
class Community:
    """A detected community of related entities."""

    community_id: int
    members: list[str]
    summary: str = ""
    doc_ids: list[str] = field(default_factory=list)


class GraphRAG:
    """Graph-enhanced RAG pipeline for network knowledge retrieval.

    Combines entity-aware graph traversal with TF-IDF text retrieval
    to produce context that captures both textual relevance and
    structural relationships in the knowledge graph.
    """

    def __init__(
        self,
        max_features: int = 5000,
        community_resolution: float = 1.0,
    ) -> None:
        self._vectorizer = TfidfVectorizer(
            max_features=max_features,
            stop_words="english",
            ngram_range=(1, 2),
            sublinear_tf=True,
        )
        self._community_resolution = community_resolution
        self._docs: list[Document] = []
        self._entity_index: EntityIndex | None = None
        self._graph: nx.DiGraph | None = None
        self._communities: list[Community] = []
        self._doc_vectors: NDArray[np.float64] | None = None
        self._community_summaries: dict[int, str] = {}
        self._built = False

    @property
    def is_built(self) -> bool:
        """Whether the index has been built."""
        return self._built

    @property
    def graph(self) -> nx.DiGraph | None:
        """The underlying knowledge graph."""
        return self._graph

    @property
    def communities(self) -> list[Community]:
        """Detected entity communities."""
        return self._communities

    @property
    def entity_index(self) -> EntityIndex | None:
        """The entity index."""
        return self._entity_index

    def build(self, docs: list[Document]) -> None:
        """Build the graph-enhanced retrieval index.

        Steps:
        1. Extract entities from all documents.
        2. Build entity relationship graph.
        3. Detect communities via Louvain algorithm.
        4. Generate community summaries.
        5. Build TF-IDF index over documents.
        """
        self._docs = docs

        # Step 1: Entity extraction
        from graphrag_network_knowledge.entities import build_entity_index

        self._entity_index = build_entity_index(docs)

        # Step 2: Graph construction
        self._graph = build_knowledge_graph(self._entity_index, docs)

        # Step 3: Community detection
        self._communities = self._detect_communities()

        # Step 4: Community summaries
        self._community_summaries = self._generate_community_summaries()

        # Step 5: TF-IDF on full documents
        if docs:
            texts = [d.content for d in docs]
            self._doc_vectors = self._vectorizer.fit_transform(texts).toarray()

        self._built = True

    def query(self, question: str, top_k: int = 5) -> list[GraphRetrievalResult]:
        """Retrieve relevant context using graph-enhanced methods.

        Combines multiple retrieval strategies:
        1. Entity-centric: find entities in query, retrieve their neighborhoods.
        2. Community-based: find relevant communities, return their summaries.
        3. Subgraph retrieval: extract connected subgraphs around query entities.
        4. Text similarity: TF-IDF baseline for coverage.

        Results are merged and re-ranked by combined score.

        Args:
            question: Natural language query.
            top_k: Number of results to return.

        Returns:
            List of GraphRetrievalResult sorted by score descending.
        """
        if not self._built:
            msg = "Index not built. Call build() first."
            raise RuntimeError(msg)

        all_results: list[GraphRetrievalResult] = []

        # Strategy 1: Entity-centric retrieval
        entity_results = self._entity_centric_search(question)
        all_results.extend(entity_results)

        # Strategy 2: Community-based retrieval
        community_results = self._community_search(question)
        all_results.extend(community_results)

        # Strategy 3: Subgraph retrieval
        subgraph_results = self._subgraph_search(question)
        all_results.extend(subgraph_results)

        # Strategy 4: TF-IDF text search
        text_results = self._text_search(question)
        all_results.extend(text_results)

        # Merge and deduplicate by source doc IDs
        merged = self._merge_results(all_results)

        # Re-rank and return top-k
        merged.sort(key=lambda r: r.score, reverse=True)
        for i, result in enumerate(merged[:top_k]):
            result.rank = i + 1

        return merged[:top_k]

    def _entity_centric_search(
        self, question: str
    ) -> list[GraphRetrievalResult]:
        """Find entities mentioned in the query and retrieve their document contexts."""
        if self._entity_index is None or self._graph is None:
            return []

        results: list[GraphRetrievalResult] = []
        question_lower = question.lower()

        # Find matching entities
        matched_entities: list[str] = []
        for name in self._entity_index.all_names():
            if name in question_lower or name.replace("-", " ") in question_lower:
                matched_entities.append(name)

        if not matched_entities:
            return []

        # For each matched entity, get its graph neighbors and their documents
        for entity_name in matched_entities:
            if entity_name not in self._graph:
                continue

            # Get 1-hop neighbors
            neighbors = list(self._graph.predecessors(entity_name)) + list(
                self._graph.successors(entity_name)
            )

            # Collect all relevant doc IDs
            node_data = self._graph.nodes[entity_name]
            doc_ids: list[str] = list(node_data.get("doc_ids", []))

            neighbor_entities = [entity_name]
            for neighbor in neighbors[:10]:
                neighbor_data = self._graph.nodes.get(neighbor, {})
                neighbor_doc_ids = neighbor_data.get("doc_ids", [])
                doc_ids.extend(neighbor_doc_ids)
                neighbor_entities.append(neighbor)

            doc_ids = list(set(doc_ids))

            # Build context text from relevant documents
            context_parts: list[str] = []
            for doc in self._docs:
                if doc.doc_id in doc_ids:
                    context_parts.append(f"[{doc.title}] {doc.content[:300]}")

            if context_parts:
                text = " | ".join(context_parts[:5])
                edge_count = sum(
                    1 for n in neighbors if self._graph.has_edge(entity_name, n)
                    or self._graph.has_edge(n, entity_name)
                )
                score = 0.8 + 0.05 * min(edge_count, 4)

                results.append(
                    GraphRetrievalResult(
                        text=text,
                        score=score,
                        rank=0,
                        source_doc_ids=doc_ids,
                        entities=neighbor_entities,
                        retrieval_method="entity-centric",
                    )
                )

        return results

    def _community_search(
        self, question: str
    ) -> list[GraphRetrievalResult]:
        """Find relevant communities and return their summaries."""
        if not self._communities or not self._community_summaries:
            return []

        results: list[GraphRetrievalResult] = []
        question_lower = question.lower()

        for community in self._communities:
            # Score community by member overlap with query
            member_hits = sum(
                1 for m in community.members
                if m in question_lower or m.replace("-", " ") in question_lower
            )
            if member_hits == 0:
                continue

            summary = self._community_summaries.get(community.community_id, "")
            if not summary:
                continue

            score = 0.6 + 0.15 * min(member_hits, 3)
            results.append(
                GraphRetrievalResult(
                    text=summary,
                    score=score,
                    rank=0,
                    source_doc_ids=community.doc_ids,
                    entities=community.members[:10],
                    retrieval_method="community",
                )
            )

        return results

    def _subgraph_search(
        self, question: str
    ) -> list[GraphRetrievalResult]:
        """Extract relevant subgraph and summarize its structure."""
        if self._entity_index is None or self._graph is None:
            return []

        question_lower = question.lower()
        seed_entities: list[str] = []

        for name in self._entity_index.all_names():
            if name in question_lower or name.replace("-", " ") in question_lower:
                if name in self._graph:
                    seed_entities.append(name)

        if not seed_entities:
            return []

        # BFS to depth 2 from seed entities
        subgraph_nodes: set[str] = set()
        for seed in seed_entities[:5]:
            subgraph_nodes.add(seed)
            for neighbor in self._graph.successors(seed):
                subgraph_nodes.add(neighbor)
                for n2 in list(self._graph.successors(neighbor))[:5]:
                    subgraph_nodes.add(n2)
            for neighbor in self._graph.predecessors(seed):
                subgraph_nodes.add(neighbor)

        if len(subgraph_nodes) < 2:
            return []

        subgraph = self._graph.subgraph(subgraph_nodes)

        # Build a textual summary of the subgraph structure
        edge_descriptions: list[str] = []
        for src, tgt, data in subgraph.edges(data=True):
            rel_type = data.get("relation_type", "related-to")
            edge_descriptions.append(f"{src} --[{rel_type}]--> {tgt}")

        if not edge_descriptions:
            return []

        text = (
            f"Knowledge subgraph ({len(subgraph_nodes)} entities, "
            f"{subgraph.number_of_edges()} relationships): "
            + "; ".join(edge_descriptions[:15])
        )

        # Collect doc IDs from subgraph nodes
        doc_ids: list[str] = []
        for node in subgraph_nodes:
            node_data = self._graph.nodes.get(node, {})
            doc_ids.extend(node_data.get("doc_ids", []))
        doc_ids = list(set(doc_ids))

        return [
            GraphRetrievalResult(
                text=text,
                score=0.7,
                rank=0,
                source_doc_ids=doc_ids,
                entities=list(subgraph_nodes)[:10],
                retrieval_method="subgraph",
            )
        ]

    def _text_search(
        self, question: str
    ) -> list[GraphRetrievalResult]:
        """Fall back to TF-IDF text similarity search."""
        if self._doc_vectors is None or len(self._docs) == 0:
            return []

        query_vec = self._vectorizer.transform([question]).toarray()
        query_norm = np.linalg.norm(query_vec, axis=1, keepdims=True)
        query_norm = np.where(query_norm == 0, 1.0, query_norm)

        doc_norms = np.linalg.norm(self._doc_vectors, axis=1, keepdims=True)
        doc_norms = np.where(doc_norms == 0, 1.0, doc_norms)

        scores = (
            (query_vec / query_norm) @ (self._doc_vectors / doc_norms).T
        )[0]

        top_indices = np.argsort(scores)[::-1][:3]
        results: list[GraphRetrievalResult] = []
        for idx in top_indices:
            score = float(scores[idx])
            if score > 0.0:
                doc = self._docs[idx]
                results.append(
                    GraphRetrievalResult(
                        text=f"[{doc.title}] {doc.content[:400]}",
                        score=score * 0.5,
                        rank=0,
                        source_doc_ids=[doc.doc_id],
                        entities=[],
                        retrieval_method="text-tfidf",
                    )
                )

        return results

    def _detect_communities(self) -> list[Community]:
        """Detect communities in the knowledge graph using greedy modularity."""
        if self._graph is None or self._graph.number_of_nodes() == 0:
            return []

        undirected = self._graph.to_undirected()

        # Use greedy modularity communities
        try:
            community_sets = list(
                nx.community.greedy_modularity_communities(
                    undirected,
                    resolution=self._community_resolution,
                )
            )
        except Exception:
            return []

        communities: list[Community] = []
        for i, members_set in enumerate(community_sets):
            members = sorted(members_set)
            if len(members) < 2:
                continue

            # Collect doc IDs for community members
            doc_ids: list[str] = []
            for member in members:
                node_data = self._graph.nodes.get(member, {})
                doc_ids.extend(node_data.get("doc_ids", []))
            doc_ids = list(set(doc_ids))

            communities.append(
                Community(
                    community_id=i,
                    members=members,
                    doc_ids=doc_ids,
                )
            )

        return communities

    def _generate_community_summaries(self) -> dict[int, str]:
        """Generate text summaries for each community.

        Since we avoid external LLM calls, summaries are constructed
        from entity types and relationship patterns within each community.
        """
        if self._graph is None:
            return {}

        summaries: dict[int, str] = {}
        for community in self._communities:
            subgraph = self._graph.subgraph(community.members)

            # Categorize members by type
            type_groups: dict[str, list[str]] = {}
            for member in community.members:
                node_data = self._graph.nodes.get(member, {})
                etype = node_data.get("entity_type", "unknown")
                if etype not in type_groups:
                    type_groups[etype] = []
                type_groups[etype].append(member)

            # Build summary
            parts: list[str] = []
            parts.append(
                f"Community {community.community_id} "
                f"({len(community.members)} entities, "
                f"{subgraph.number_of_edges()} relationships)"
            )

            for etype, members in sorted(type_groups.items()):
                parts.append(f"  {etype}: {', '.join(members[:8])}")

            # Key relationships
            edge_types: dict[str, int] = {}
            for _, _, data in subgraph.edges(data=True):
                rel = data.get("relation_type", "unknown")
                edge_types[rel] = edge_types.get(rel, 0) + 1

            if edge_types:
                rel_desc = ", ".join(
                    f"{k}({v})" for k, v in sorted(
                        edge_types.items(), key=lambda x: -x[1]
                    )[:5]
                )
                parts.append(f"  relationships: {rel_desc}")

            # Related documents
            doc_titles: list[str] = []
            for doc in self._docs:
                if doc.doc_id in community.doc_ids:
                    doc_titles.append(doc.title)
            if doc_titles:
                parts.append(f"  sources: {'; '.join(doc_titles[:5])}")

            summary = " | ".join(parts)
            summaries[community.community_id] = summary
            community.summary = summary

        return summaries

    def _merge_results(
        self, results: list[GraphRetrievalResult]
    ) -> list[GraphRetrievalResult]:
        """Merge results from multiple strategies, boosting diverse sources."""
        if not results:
            return []

        # Group by primary source doc
        seen_doc_sets: list[set[str]] = []
        merged: list[GraphRetrievalResult] = []

        for result in sorted(results, key=lambda r: r.score, reverse=True):
            doc_set = set(result.source_doc_ids)
            is_duplicate = False
            for existing_docs in seen_doc_sets:
                overlap = len(doc_set & existing_docs)
                if overlap > 0 and overlap / max(len(doc_set), 1) > 0.5:
                    is_duplicate = True
                    break

            if not is_duplicate:
                merged.append(result)
                seen_doc_sets.append(doc_set)

        return merged

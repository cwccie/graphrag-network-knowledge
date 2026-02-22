"""Standard RAG implementation using TF-IDF vectorization.

Provides chunk-and-embed retrieval as the baseline comparison for
GraphRAG. Uses scikit-learn TF-IDF with cosine similarity -- no
external API dependencies.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from numpy.typing import NDArray
from sklearn.feature_extraction.text import TfidfVectorizer

from graphrag_network_knowledge.corpus import Document


@dataclass
class Chunk:
    """A text chunk from a document."""

    chunk_id: str
    doc_id: str
    text: str
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass
class RetrievalResult:
    """A single retrieval result with relevance score."""

    chunk: Chunk
    score: float
    rank: int


class StandardRAG:
    """Standard RAG pipeline: chunk, embed with TF-IDF, retrieve via cosine similarity.

    This serves as the baseline retrieval method against which GraphRAG
    is compared.
    """

    def __init__(
        self,
        chunk_size: int = 300,
        chunk_overlap: int = 50,
        max_features: int = 5000,
    ) -> None:
        self._chunk_size = chunk_size
        self._chunk_overlap = chunk_overlap
        self._vectorizer = TfidfVectorizer(
            max_features=max_features,
            stop_words="english",
            ngram_range=(1, 2),
            sublinear_tf=True,
        )
        self._chunks: list[Chunk] = []
        self._tfidf_matrix: NDArray[np.float64] | None = None
        self._built = False

    @property
    def chunk_count(self) -> int:
        """Number of chunks in the index."""
        return len(self._chunks)

    @property
    def is_built(self) -> bool:
        """Whether the index has been built."""
        return self._built

    def build(self, docs: list[Document]) -> None:
        """Build the retrieval index from documents.

        Chunks each document, computes TF-IDF vectors, and stores
        them for similarity search.
        """
        self._chunks = []
        for doc in docs:
            chunks = self._chunk_document(doc)
            self._chunks.extend(chunks)

        if not self._chunks:
            self._built = True
            return

        texts = [c.text for c in self._chunks]
        self._tfidf_matrix = self._vectorizer.fit_transform(texts).toarray()
        self._built = True

    def query(self, question: str, top_k: int = 5) -> list[RetrievalResult]:
        """Retrieve the most relevant chunks for a question.

        Args:
            question: Natural language query.
            top_k: Number of results to return.

        Returns:
            List of RetrievalResult sorted by relevance score descending.

        Raises:
            RuntimeError: If index has not been built.
        """
        if not self._built:
            msg = "Index not built. Call build() first."
            raise RuntimeError(msg)

        if self._tfidf_matrix is None or len(self._chunks) == 0:
            return []

        query_vec = self._vectorizer.transform([question]).toarray()
        scores = _cosine_similarity(query_vec, self._tfidf_matrix)[0]

        top_indices = np.argsort(scores)[::-1][:top_k]
        results = []
        for rank, idx in enumerate(top_indices):
            score = float(scores[idx])
            if score > 0.0:
                results.append(
                    RetrievalResult(
                        chunk=self._chunks[idx],
                        score=score,
                        rank=rank + 1,
                    )
                )

        return results

    def _chunk_document(self, doc: Document) -> list[Chunk]:
        """Split a document into overlapping text chunks."""
        words = doc.content.split()
        chunks: list[Chunk] = []

        if len(words) <= self._chunk_size:
            chunks.append(
                Chunk(
                    chunk_id=f"{doc.doc_id}-chunk-0",
                    doc_id=doc.doc_id,
                    text=doc.content,
                    metadata={
                        "title": doc.title,
                        "category": doc.category,
                    },
                )
            )
            return chunks

        start = 0
        chunk_idx = 0
        while start < len(words):
            end = min(start + self._chunk_size, len(words))
            chunk_text = " ".join(words[start:end])
            chunks.append(
                Chunk(
                    chunk_id=f"{doc.doc_id}-chunk-{chunk_idx}",
                    doc_id=doc.doc_id,
                    text=chunk_text,
                    metadata={
                        "title": doc.title,
                        "category": doc.category,
                    },
                )
            )
            if end >= len(words):
                break
            start += self._chunk_size - self._chunk_overlap
            chunk_idx += 1

        return chunks


def _cosine_similarity(
    query: NDArray[np.float64],
    matrix: NDArray[np.float64],
) -> NDArray[np.float64]:
    """Compute cosine similarity between query vector and matrix rows."""
    query_norm = np.linalg.norm(query, axis=1, keepdims=True)
    matrix_norm = np.linalg.norm(matrix, axis=1, keepdims=True)

    # Avoid division by zero
    query_norm = np.where(query_norm == 0, 1.0, query_norm)
    matrix_norm = np.where(matrix_norm == 0, 1.0, matrix_norm)

    query_normalized = query / query_norm
    matrix_normalized = matrix / matrix_norm

    return query_normalized @ matrix_normalized.T

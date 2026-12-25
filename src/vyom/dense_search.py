"""Meaning-based search over the chunks, using the saved embeddings."""

import numpy

from vyom.config import EMBEDDINGS_FILE
from vyom.embedder import embed_question


def load_embeddings(chunks):
    """Load the saved table of chunk embeddings and check that it fits the chunks."""
    embeddings = numpy.load(EMBEDDINGS_FILE)

    # Row i must belong to chunk i. If the counts differ, the files are out of date.
    if len(embeddings) != len(chunks):
        raise ValueError(
            "Found "
            + str(len(embeddings))
            + " embeddings but "
            + str(len(chunks))
            + " chunks. Run scripts/build_embeddings.py again."
        )
    return embeddings


def search(model, embeddings, chunks, question, top_count):
    """Return the top_count chunks whose meaning is closest to the question.

    Each result is a copy of the chunk with an extra "score" field, which is
    the cosine similarity. The best chunk comes first.
    """
    question_row = embed_question(model, question)

    # Table (number of chunks x 384) times row (384) gives one score per chunk
    scores = numpy.dot(embeddings, question_row)

    # The score is negative, so that sorting from small to large puts the best first
    pairs = []
    for position in range(len(chunks)):
        pairs.append((-float(scores[position]), position))
    pairs.sort()

    results = []
    for negative_score, position in pairs[:top_count]:
        result = dict(chunks[position])
        result["score"] = -negative_score
        results.append(result)

    return results
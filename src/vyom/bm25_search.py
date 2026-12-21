"""Keyword search over the chunks using BM25."""

import json

from rank_bm25 import BM25Okapi

from vyom.config import CHUNKS_FILE
from vyom.text_tools import split_into_words


def load_chunks():
    """Read data/chunks.jsonl and return a list of chunk dictionaries."""
    chunks = []
    with open(CHUNKS_FILE, "r", encoding="utf-8") as chunks_file:
        for line in chunks_file:
            chunks.append(json.loads(line))
    return chunks


def build_index(chunks):
    """Build the BM25 index from the text of every chunk.

    The library needs each chunk as a list of words, so we split them first.
    """
    tokenized_chunks = []
    for chunk in chunks:
        tokenized_chunks.append(split_into_words(chunk["text"]))
    return BM25Okapi(tokenized_chunks)


def search(index, chunks, question, top_count):
    """Return the top_count best matching chunks for a question, best first.

    Each result is a copy of the chunk with an extra "score" field. Chunks
    that share no word with the question are left out.
    """
    # One score per chunk, in the same order as the chunks list
    scores = index.get_scores(split_into_words(question))

    # Pair each score with the chunk position. The score is negative, so that
    # sorting from small to large puts the best chunk first.
    pairs = []
    for position in range(len(chunks)):
        pairs.append((-float(scores[position]), position))
    pairs.sort()

    results = []
    for negative_score, position in pairs[:top_count]:
        score = -negative_score
        if score <= 0:
            # Every chunk after this one has no matching word, so we stop
            break

        result = dict(chunks[position])
        result["score"] = score
        results.append(result)

    return results
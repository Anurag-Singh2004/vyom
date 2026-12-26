"""Combines several ranked lists of chunks into one list (reciprocal rank fusion)."""

# The usual value for RRF. A larger number makes the lists count more equally.
RRF_CONSTANT = 60


def fuse_rankings(ranked_lists, top_count):
    """Merge ranked lists of chunks into one list of the top_count best chunks.

    A chunk at position rank (1 is the best) in a list earns 1 / (60 + rank)
    points from that list. Points from all lists are added up, so chunks that
    appear high in several lists end up first.
    """
    fused_scores = {}
    chunks_by_id = {}

    for ranked_list in ranked_lists:
        for rank, chunk in enumerate(ranked_list, start=1):
            chunk_id = chunk["chunk_id"]
            points = 1.0 / (RRF_CONSTANT + rank)
            fused_scores[chunk_id] = fused_scores.get(chunk_id, 0.0) + points
            chunks_by_id[chunk_id] = chunk

    # The score is negative so that sorting from small to large puts the best first.
    # When two chunks have the same score, the chunk_id breaks the tie the same way every time.
    pairs = []
    for chunk_id, score in fused_scores.items():
        pairs.append((-score, chunk_id))
    pairs.sort()

    results = []
    for negative_score, chunk_id in pairs[:top_count]:
        result = dict(chunks_by_id[chunk_id])
        # The original BM25 or dense score is replaced by the fused score
        result["score"] = -negative_score
        results.append(result)

    return results
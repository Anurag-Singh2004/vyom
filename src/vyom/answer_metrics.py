"""Decides how to score one answer to a test question."""

from vyom.metrics import is_hit

# The four possible outcomes for one question that has an answer in the corpus
GROUNDED = "grounded"
ANSWERED_NOT_GROUNDED = "answered_not_grounded"
WRONGLY_REFUSED = "refused_but_answer_was_available"
REFUSED_NOT_AVAILABLE = "refused_answer_not_in_passages"


def any_chunk_is_hit(chunks, question):
    """Say whether at least one chunk in the list holds the expected answer."""
    for chunk in chunks:
        if is_hit(chunk, question):
            return True
    return False


def get_cited_chunks(result):
    """Return the chunks that the answer cites, using the citation numbers.

    A citation number is the position (starting at 1) of a chunk in the sources.
    """
    cited_chunks = []
    for citation in result["citations"]:
        cited_chunks.append(result["sources"][citation["number"] - 1])
    return cited_chunks


def classify_result(result, question):
    """Return one of the four outcomes for a result and its test question.

    If the system answered, the answer is grounded when a cited passage holds
    the expected phrase. If it refused, the refusal is wrong when one of the
    passages it was given held the expected phrase.
    """
    if result["refused"]:
        if any_chunk_is_hit(result["sources"], question):
            return WRONGLY_REFUSED
        return REFUSED_NOT_AVAILABLE

    if any_chunk_is_hit(get_cited_chunks(result), question):
        return GROUNDED
    return ANSWERED_NOT_GROUNDED
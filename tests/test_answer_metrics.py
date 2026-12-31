"""Tests for how answers are scored in vyom.answer_metrics."""

from vyom.answer_metrics import (
    ANSWERED_NOT_GROUNDED,
    GROUNDED,
    REFUSED_NOT_AVAILABLE,
    WRONGLY_REFUSED,
    any_chunk_is_hit,
    classify_result,
    get_cited_chunks,
)

QUESTION = {"titles": ["Chandrayaan-3"], "phrases": ["LVM3 M4"]}

GOOD_CHUNK = {
    "chunk_id": "A#0",
    "title": "Chandrayaan-3",
    "heading": "Mission profile",
    "text": "It was launched aboard an LVM3 M4 rocket.",
}
OTHER_CHUNK = {
    "chunk_id": "B#0",
    "title": "LVM3",
    "heading": "Lead",
    "text": "A heavy-lift launch vehicle.",
}


def make_answer(cited_number):
    """Build a result in which the system answered and cited one passage."""
    return {
        "refused": False,
        "citations": [{"number": cited_number}],
        "sources": [GOOD_CHUNK, OTHER_CHUNK],
    }


def make_refusal(sources):
    """Build a result in which the system refused, having seen these sources."""
    return {"refused": True, "citations": [], "sources": sources}


def test_answer_citing_the_right_passage_is_grounded():
    """Passage 1 holds the expected phrase, so citing it is grounded."""
    assert classify_result(make_answer(1), QUESTION) == GROUNDED


def test_answer_citing_another_passage_is_not_grounded():
    """The right passage was available, but the answer cited a different one."""
    assert classify_result(make_answer(2), QUESTION) == ANSWERED_NOT_GROUNDED


def test_refusal_with_the_answer_among_the_sources_is_wrong():
    """The model saw the answer and still refused."""
    result = make_refusal([GOOD_CHUNK, OTHER_CHUNK])

    assert classify_result(result, QUESTION) == WRONGLY_REFUSED


def test_refusal_without_the_answer_among_the_sources_is_reasonable():
    """Search missed the answer, so refusing was the correct thing to do."""
    result = make_refusal([OTHER_CHUNK])

    assert classify_result(result, QUESTION) == REFUSED_NOT_AVAILABLE


def test_cited_number_points_to_the_right_source():
    """Citation number 2 means the second source, which is list position 1."""
    assert get_cited_chunks(make_answer(2)) == [OTHER_CHUNK]


def test_no_chunks_means_no_hit():
    """An empty list of chunks cannot hold the answer."""
    assert any_chunk_is_hit([], QUESTION) is False
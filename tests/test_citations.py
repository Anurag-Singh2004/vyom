"""Tests for the citation reader in vyom.citations."""

from vyom.citations import (
    clean_answer_text,
    find_citation_numbers,
    is_refusal,
    match_citations,
)

CHUNKS = [
        {"chunk_id": "A#0", "title": "Chandrayaan-3", "heading": "Mission profile", "url": "https://example.org/a"},
    {"chunk_id": "B#0", "title": "LVM3", "heading": "Lead", "url": "https://example.org/b"},
]


def get_chunk_ids(citations):
    """Return the chunk ids of a list of citations, in order."""
    chunk_ids = []
    for citation in citations:
        chunk_ids.append(citation["chunk_id"])
    return chunk_ids


def test_clean_answer_text_replaces_unusual_characters():
    """Wide brackets and the non-breaking hyphen must become plain characters."""
    raw_answer = "Chandrayaan\u20113 was launched by LVM3 \u30101\u3011."

    assert clean_answer_text(raw_answer) == "Chandrayaan-3 was launched by LVM3 [1]."


def test_find_citation_numbers_keeps_order_and_removes_repeats():
    """Numbers come back in order of first use, and each only once."""
    assert find_citation_numbers("A [2] and B [1][2] and C [3].") == [2, 1, 3]


def test_find_citation_numbers_ignores_other_brackets():
    """Only a whole number inside square brackets counts as a citation."""
    assert find_citation_numbers("See [a] and [] and [1].") == [1]


def test_match_citations_separates_valid_and_invalid_numbers():
    """With two chunks, 1 and 2 are valid and 7 is not."""
    citations, invalid_numbers = match_citations("Fact [1] and fact [2] and fact [7].", CHUNKS)

    assert get_chunk_ids(citations) == ["A#0", "B#0"]
    assert invalid_numbers == [7]


def test_zero_and_too_large_numbers_are_invalid():
    """Passage numbers start at 1, so 0 is invalid, and so is any number above the count."""
    citations, invalid_numbers = match_citations("Fact [0] and fact [3].", CHUNKS)

    assert citations == []
    assert invalid_numbers == [0, 3]


def test_is_refusal_accepts_the_fixed_sentence():
    """The refusal sentence counts with or without capitals and the final full stop."""
    assert is_refusal("I could not find this in the sources.") is True
    assert is_refusal("i could not find this in the sources") is True


def test_is_refusal_rejects_a_normal_answer():
    """A normal answer with a citation is not a refusal."""
    assert is_refusal("LVM3 launched it [1].") is False
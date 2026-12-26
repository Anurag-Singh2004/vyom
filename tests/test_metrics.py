"""Tests for the metrics in vyom.metrics."""

from vyom.metrics import calculate_recall, find_first_hit_rank, is_hit

QUESTION = {"titles": ["Chandrayaan-3"], "phrases": ["23 August 2023", "touched down"]}


def make_chunk(title, text):
    """Build a tiny chunk dictionary for a test."""
    return {"title": title, "text": text}


def test_hit_ignores_capital_letters():
    """A phrase in capitals must still count as a match."""
    chunk = make_chunk("Chandrayaan-3", "It landed on 23 AUGUST 2023.")

    assert is_hit(chunk, QUESTION) is True


def test_hit_needs_the_right_title():
    """The right phrase in the wrong article must not count."""
    chunk = make_chunk("Chandrayaan-2", "Something happened on 23 August 2023.")

    assert is_hit(chunk, QUESTION) is False


def test_hit_needs_a_phrase():
    """The right article without any expected phrase must not count."""
    chunk = make_chunk("Chandrayaan-3", "It was launched in July.")

    assert is_hit(chunk, QUESTION) is False


def test_first_hit_rank_finds_the_position():
    """The rank is the position (starting at 1) of the first hit."""
    results = [
        make_chunk("Chandrayaan-2", "No match here."),
        make_chunk("Chandrayaan-3", "No phrase here."),
        make_chunk("Chandrayaan-3", "The lander touched down."),
        make_chunk("Chandrayaan-3", "It landed on 23 August 2023."),
    ]

    assert find_first_hit_rank(results, QUESTION) == 3


def test_first_hit_rank_is_none_without_a_hit():
    """When no result is a hit, there is no rank."""
    results = [make_chunk("Chandrayaan-2", "No match here.")]

    assert find_first_hit_rank(results, QUESTION) is None


def test_recall_counts_only_ranks_within_k():
    """Four questions: found at rank 1, rank 3, not found, found at rank 5."""
    first_hit_ranks = [1, 3, None, 5]

    assert calculate_recall(first_hit_ranks, 1) == 0.25
    assert calculate_recall(first_hit_ranks, 3) == 0.5
    assert calculate_recall(first_hit_ranks, 5) == 0.75
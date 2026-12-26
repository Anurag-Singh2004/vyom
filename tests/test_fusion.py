"""Tests for the rank fusion in vyom.fusion."""

from vyom.fusion import fuse_rankings


def make_list(names):
    """Build a ranked list of tiny chunk dictionaries from a list of names."""
    chunks = []
    for name in names:
        chunks.append({"chunk_id": name, "text": name})
    return chunks


def get_ids(results):
    """Return the chunk ids of a result list, in order."""
    ids = []
    for result in results:
        ids.append(result["chunk_id"])
    return ids


def test_chunk_in_both_lists_wins():
    """Chunks found by both lists must come before chunks found by one."""
    first_list = make_list(["a", "b", "c"])
    second_list = make_list(["b", "c", "d"])

    results = fuse_rankings([first_list, second_list], 10)

    assert get_ids(results) == ["b", "c", "a", "d"]


def test_single_list_keeps_its_order():
    """With only one list, the order must not change."""
    only_list = make_list(["x", "y", "z"])

    results = fuse_rankings([only_list], 10)

    assert get_ids(results) == ["x", "y", "z"]


def test_top_count_limits_the_results():
    """Asking for two results must return exactly two."""
    first_list = make_list(["a", "b", "c"])
    second_list = make_list(["b", "c", "d"])

    results = fuse_rankings([first_list, second_list], 2)

    assert len(results) == 2


def test_score_of_rank_one_in_one_list():
    """A chunk at rank 1 of a single list must score 1 / 61."""
    results = fuse_rankings([make_list(["x"])], 5)

    assert round(results[0]["score"], 6) == round(1 / 61, 6)


def test_empty_input_gives_empty_result():
    """No lists in means no chunks out."""
    assert fuse_rankings([], 5) == []
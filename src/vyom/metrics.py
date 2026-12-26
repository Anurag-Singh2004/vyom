"""Measures how well a search finds the right chunks for the test questions."""

import json


def load_questions(file_path):
    """Read the test questions from a .jsonl file, one JSON object per line."""
    questions = []
    with open(file_path, "r", encoding="utf-8") as questions_file:
        for line in questions_file:
            if line.strip() != "":
                questions.append(json.loads(line))
    return questions


def is_hit(chunk, question):
    """Say whether a chunk holds the answer to a test question.

    A chunk is a hit when it comes from one of the expected articles and its
    text contains one of the expected phrases, ignoring capital letters.
    """
    if chunk["title"] not in question["titles"]:
        return False

    chunk_text = chunk["text"].lower()
    for phrase in question["phrases"]:
        if phrase.lower() in chunk_text:
            return True

    return False


def find_first_hit_rank(results, question):
    """Return the position (1 is the best) of the first hit in a result list.

    Returns None when none of the results is a hit.
    """
    for rank, chunk in enumerate(results, start=1):
        if is_hit(chunk, question):
            return rank
    return None


def calculate_recall(first_hit_ranks, k):
    """Return the share of questions whose first hit is within the top k results.

    first_hit_ranks has one entry per question: a rank, or None for a miss.
    """
    found_count = 0
    for rank in first_hit_ranks:
        if rank is not None and rank <= k:
            found_count = found_count + 1
    return found_count / len(first_hit_ranks)

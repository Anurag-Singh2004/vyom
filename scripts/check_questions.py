"""Checks that every test question has at least one chunk that counts as a hit.

Run from the project folder with: PYTHONPATH=src python scripts/check_questions.py
"""

from vyom.bm25_search import load_chunks
from vyom.config import PROJECT_FOLDER
from vyom.metrics import is_hit, load_questions

QUESTIONS_FILE = PROJECT_FOLDER / "eval" / "questions.jsonl"


def count_hit_chunks(chunks, question):
    """Count how many chunks in the whole corpus are a hit for this question."""
    hit_count = 0
    for chunk in chunks:
        if is_hit(chunk, question):
            hit_count = hit_count + 1
    return hit_count


def main():
    """Print how many matching chunks each question has, and flag the ones with none."""
    chunks = load_chunks()
    questions = load_questions(QUESTIONS_FILE)

    questions_without_match = 0
    for number, question in enumerate(questions, start=1):
        hit_count = count_hit_chunks(chunks, question)

        if hit_count == 0:
            questions_without_match = questions_without_match + 1
            print(number, "| NO MATCH |", question["question"], "|", question["phrases"])
        else:
            print(number, "|", hit_count, "matching chunk(s) |", question["question"])

    good_count = len(questions) - questions_without_match
    print()
    print(good_count, "of", len(questions), "questions have at least one matching chunk.")


if __name__ == "__main__":
    main()
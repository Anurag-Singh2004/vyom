"""Compares the best dense score of real questions with that of unanswerable ones.

Run from the project folder with: PYTHONPATH=src python scripts/measure_scores.py
"""

from vyom.config import PROJECT_FOLDER
from vyom.hybrid_search import SearchEngine
from vyom.metrics import load_questions

QUESTIONS_FILE = PROJECT_FOLDER / "eval" / "questions.jsonl"
UNANSWERABLE_FILE = PROJECT_FOLDER / "eval" / "unanswerable.txt"

# How many of the lowest-scoring real questions we print
REAL_ROWS_TO_SHOW = 10


def read_lines(file_path):
    """Read a text file and return its non-empty lines."""
    lines = []
    with open(file_path, "r", encoding="utf-8") as text_file:
        for line in text_file:
            stripped_line = line.strip()
            if stripped_line != "":
                lines.append(stripped_line)
    return lines


def measure(engine, questions):
    """Return (score, title, question) for each question, sorted from low to high.

    The score and the title belong to the single best dense chunk for the question.
    """
    rows = []
    for question in questions:
        best_chunk = engine.search_dense(question, 1)[0]
        rows.append((best_chunk["score"], best_chunk["title"], question))
    rows.sort()
    return rows


def print_rows(heading, rows):
    """Print a heading and one line per row: score, best article, question."""
    print(heading)
    for score, title, question in rows:
        print(" ", round(score, 3), "|", title, "|", question)
    print()


def main():
    """Measure both groups of questions and print how well they separate."""
    engine = SearchEngine()

    real_questions = []
    for question in load_questions(QUESTIONS_FILE):
        real_questions.append(question["question"])
    unanswerable_questions = read_lines(UNANSWERABLE_FILE)

    real_rows = measure(engine, real_questions)
    unanswerable_rows = measure(engine, unanswerable_questions)

    print_rows("Unanswerable questions (low to high):", unanswerable_rows)
    print_rows("Real questions, lowest " + str(REAL_ROWS_TO_SHOW) + ":", real_rows[:REAL_ROWS_TO_SHOW])

    lowest_real = real_rows[0][0]
    highest_unanswerable = unanswerable_rows[-1][0]
    print("Lowest real score:", round(lowest_real, 3))
    print("Highest unanswerable score:", round(highest_unanswerable, 3))

    # How many real questions would be refused if the threshold sat at the top
    # unanswerable score, and how many unanswerable ones score above the lowest real one
    real_at_risk = 0
    for score, title, question in real_rows:
        if score <= highest_unanswerable:
            real_at_risk = real_at_risk + 1
    unanswerable_at_risk = 0
    for score, title, question in unanswerable_rows:
        if score >= lowest_real:
            unanswerable_at_risk = unanswerable_at_risk + 1

    print("Real questions at or below the highest unanswerable score:", real_at_risk, "of", len(real_rows))
    print("Unanswerable questions at or above the lowest real score:", unanswerable_at_risk, "of", len(unanswerable_rows))


if __name__ == "__main__":
    main()
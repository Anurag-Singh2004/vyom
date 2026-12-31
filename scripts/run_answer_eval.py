"""Measures the answers of the whole system for one search method.

Run from the project folder with one of:
    PYTHONPATH=src python scripts/run_answer_eval.py hybrid
    PYTHONPATH=src python scripts/run_answer_eval.py dense

The free Groq plan allows only a limited number of requests per day. Progress
is saved after every question, so a stopped run continues where it stopped.
"""

import json
import sys
import time
from datetime import UTC, datetime

from eval_summary import print_summary, summarize
from measure_scores import read_lines

from vyom.answer_metrics import classify_result
from vyom.answerer import CHUNKS_FOR_ANSWER, MINIMUM_TOP_DENSE_SCORE, answer_question
from vyom.config import GROQ_MODEL, PROJECT_FOLDER
from vyom.hybrid_search import SearchEngine
from vyom.metrics import load_questions

QUESTIONS_FILE = PROJECT_FOLDER / "eval" / "questions.jsonl"
UNANSWERABLE_FILE = PROJECT_FOLDER / "eval" / "unanswerable.txt"
RESULTS_FOLDER = PROJECT_FOLDER / "eval" / "results"

# The two ways of finding the passages that we compare
METHODS = ["hybrid", "dense"]

# Groq's free tier limits requests and tokens per minute, so we pause after every call
PAUSE_SECONDS = 5


def describe_citations(result):
    """List the title and heading of every passage that the answer cites."""
    cited_passages = []
    for citation in result["citations"]:
        cited_passages.append({"title": citation["title"], "heading": citation["heading"]})
    return cited_passages


def load_progress(results_path):
    """Read the rows saved by an earlier run, or start with empty lists."""
    if not results_path.exists():
        return {"real_questions": [], "unanswerable_questions": []}

    with open(results_path, "r", encoding="utf-8") as results_file:
        saved = json.load(results_file)
    return {
        "real_questions": saved["real_questions"],
        "unanswerable_questions": saved["unanswerable_questions"],
    }


def save_progress(results_path, method, progress, summary):
    """Write the rows and the settings of this run to a JSON file.

    The summary is None until every question has been answered.
    """
    output = {
        "date": datetime.now(UTC).date().isoformat(),
        "model": GROQ_MODEL,
        "method": method,
        "chunks_for_answer": CHUNKS_FOR_ANSWER,
        "minimum_top_dense_score": MINIMUM_TOP_DENSE_SCORE,
        "summary": summary,
        "real_questions": progress["real_questions"],
        "unanswerable_questions": progress["unanswerable_questions"],
    }
    results_path.parent.mkdir(parents=True, exist_ok=True)
    with open(results_path, "w", encoding="utf-8") as results_file:
        json.dump(output, results_file, indent=2, ensure_ascii=False)


def is_done(rows, question_text):
    """Say whether a question already has a saved row."""
    for row in rows:
        if row["question"] == question_text:
            return True
    return False


def pause_if_model_was_called(result):
    """Wait a little after a call to Groq. Refusals by the threshold need no wait."""
    if result["raw_model_answer"] is not None:
        time.sleep(PAUSE_SECONDS)


def evaluate_real_questions(engine, questions, method, progress, results_path):
    """Answer the real questions that have no saved row yet, and save after each one."""
    rows = progress["real_questions"]
    for number, question in enumerate(questions, start=1):
        if is_done(rows, question["question"]):
            continue

        result = answer_question(engine, question["question"], method)
        label = classify_result(result, question)
        print(method, number, "/", len(questions), label)

        rows.append(
            {
                "question": question["question"],
                "label": label,
                "refusal_reason": result["refusal_reason"],
                "top_dense_score": round(result["top_dense_score"], 3),
                "answer": result["answer"],
                "cited": describe_citations(result),
            }
        )
        save_progress(results_path, method, progress, None)
        pause_if_model_was_called(result)


def evaluate_unanswerable(engine, questions, method, progress, results_path):
    """Answer the unanswerable questions that have no saved row yet, and save after each one."""
    rows = progress["unanswerable_questions"]
    for number, question in enumerate(questions, start=1):
        if is_done(rows, question):
            continue

        result = answer_question(engine, question, method)
        print(method, "unanswerable", number, "/", len(questions), "refused:", result["refused"])

        rows.append(
            {
                "question": question,
                "refused": result["refused"],
                "refusal_reason": result["refusal_reason"],
                "top_dense_score": round(result["top_dense_score"], 3),
                "answer": result["answer"],
            }
        )
        save_progress(results_path, method, progress, None)
        pause_if_model_was_called(result)


def main():
    """Evaluate one method, print its summary and save the results."""
    if len(sys.argv) != 2 or sys.argv[1] not in METHODS:
        print("Usage: python scripts/run_answer_eval.py hybrid|dense")
        return

    method = sys.argv[1]
    results_path = RESULTS_FOLDER / ("answers_" + method + ".json")
    progress = load_progress(results_path)

    engine = SearchEngine()
    real_questions = load_questions(QUESTIONS_FILE)
    unanswerable_questions = read_lines(UNANSWERABLE_FILE)

    try:
        evaluate_real_questions(engine, real_questions, method, progress, results_path)
        evaluate_unanswerable(engine, unanswerable_questions, method, progress, results_path)
    except RuntimeError as error:
        print("Stopped:", error)
        print("Progress is saved. Run the same command later to continue.")
        return

    summary = summarize(progress["real_questions"], progress["unanswerable_questions"])
    print_summary(method, summary, progress["real_questions"], progress["unanswerable_questions"])
    save_progress(results_path, method, progress, summary)
    print()
    print("Saved to", results_path)


if __name__ == "__main__":
    main()

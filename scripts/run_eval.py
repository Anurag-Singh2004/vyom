"""Measures BM25, dense and hybrid search on the test questions.

Run from the project folder with: PYTHONPATH=src python scripts/run_eval.py
"""

import json
from datetime import UTC, datetime

from vyom.config import PROJECT_FOLDER
from vyom.hybrid_search import SearchEngine
from vyom.metrics import calculate_recall, find_first_hit_rank, load_questions

QUESTIONS_FILE = PROJECT_FOLDER / "eval" / "questions.jsonl"
RESULTS_FILE = PROJECT_FOLDER / "eval" / "results" / "retrieval.json"

# A search is correct for a question if a hit is among its top K results
K = 5


def rank_text(rank):
    """Return the rank as text, or a dash when the search found no hit."""
    if rank is None:
        return "-"
    return str(rank)


def measure_method(search_function, questions):
    """Run one search on every question and return the first hit rank of each."""
    ranks = []
    for question in questions:
        results = search_function(question["question"], K)
        ranks.append(find_first_hit_rank(results, question))
    return ranks


def print_table(questions, ranks_by_method):
    """Print the rank of the first hit for every question and every search."""
    print("Rank of the first hit in the top", K, "(a dash means no hit)")
    print("No | BM25 | Dense | Hybrid | Question")

    for position, question in enumerate(questions):
        print(
            position + 1,
            "|",
            rank_text(ranks_by_method["bm25"][position]),
            "|",
            rank_text(ranks_by_method["dense"][position]),
            "|",
            rank_text(ranks_by_method["hybrid"][position]),
            "|",
            question["question"],
        )


def save_results(question_count, recall_by_method, ranks_by_method):
    """Write the numbers to eval/results/retrieval.json, so the README can cite them."""
    results = {
        "date": datetime.now(UTC).date().isoformat(),
        "k": K,
        "question_count": question_count,
        "recall_at_k": recall_by_method,
        "first_hit_rank": ranks_by_method,
    }
    RESULTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(RESULTS_FILE, "w", encoding="utf-8") as results_file:
        json.dump(results, results_file, indent=2)


def main():
    """Measure the three searches, print the results and save them."""
    engine = SearchEngine()
    questions = load_questions(QUESTIONS_FILE)

    searches = {
        "bm25": engine.search_bm25,
        "dense": engine.search_dense,
        "hybrid": engine.search_hybrid,
    }

    ranks_by_method = {}
    recall_by_method = {}
    for method_name, search_function in searches.items():
        ranks = measure_method(search_function, questions)
        ranks_by_method[method_name] = ranks
        recall_by_method[method_name] = round(calculate_recall(ranks, K), 3)

    print_table(questions, ranks_by_method)
    print()
    print("Recall@" + str(K), "on", len(questions), "questions:")
    for method_name, recall in recall_by_method.items():
        print(" ", method_name, recall)

    save_results(len(questions), recall_by_method, ranks_by_method)
    print("Saved to", RESULTS_FILE)


if __name__ == "__main__":
    main()
"""Type a question and see the best BM25 chunks. Press Enter on an empty line to quit.

Run from the project folder with: PYTHONPATH=src python scripts/try_bm25.py
"""

from vyom.bm25_search import build_index, load_chunks, search

RESULTS_TO_SHOW = 3
PREVIEW_CHARACTERS = 250


def show_result(rank, result):
    """Print one search result: where it came from, its score and a text preview."""
    print(rank, ".", result["title"], "|", result["heading"], "| score", round(result["score"], 2))
    print("   ", result["text"][:PREVIEW_CHARACTERS], "...")
    print("   ", result["url"])


def main():
    """Load the chunks, build the index, then answer typed questions until Enter."""
    chunks = load_chunks()
    index = build_index(chunks)
    print("Loaded", len(chunks), "chunks. Type a question, or press Enter to quit.")

    while True:
        question = input("\nQuestion: ").strip()
        if question == "":
            break

        results = search(index, chunks, question, RESULTS_TO_SHOW)
        if len(results) == 0:
            print("No chunk shares a word with this question.")
            continue

        for rank, result in enumerate(results, start=1):
            show_result(rank, result)


if __name__ == "__main__":
    main()
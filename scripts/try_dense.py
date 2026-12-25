"""Type a question and see the best dense-search chunks. Press Enter on an empty line to quit.

Run from the project folder with: PYTHONPATH=src python scripts/try_dense.py
"""

from vyom.bm25_search import load_chunks
from vyom.dense_search import load_embeddings, search
from vyom.embedder import load_model

RESULTS_TO_SHOW = 3
PREVIEW_CHARACTERS = 250


def show_result(rank, result):
    """Print one search result: where it came from, its score and a text preview."""
    print(rank, ".", result["title"], "|", result["heading"], "| score", round(result["score"], 2))
    print("   ", result["text"][:PREVIEW_CHARACTERS], "...")
    print("   ", result["url"])


def main():
    """Load everything once, then answer typed questions until an empty line."""
    chunks = load_chunks()
    embeddings = load_embeddings(chunks)
    model = load_model()
    print("Loaded", len(chunks), "chunks. Type a question, or press Enter to quit.")

    while True:
        question = input("\nQuestion: ").strip()
        if question == "":
            break

        for rank, result in enumerate(search(model, embeddings, chunks, question, RESULTS_TO_SHOW), start=1):
            show_result(rank, result)


if __name__ == "__main__":
    main()
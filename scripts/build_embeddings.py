"""Embeds every chunk once and saves the numbers to data/embeddings.npy.

Run from the project folder with: PYTHONPATH=src python scripts/build_embeddings.py
"""

import numpy

from vyom.bm25_search import load_chunks
from vyom.config import EMBEDDINGS_FILE
from vyom.embedder import embed_texts, load_model


def main():
    """Embed the text of all chunks and save the table of numbers."""
    chunks = load_chunks()

    texts = []
    for chunk in chunks:
        texts.append(chunk["text"])

    model = load_model()
    print("Embedding", len(texts), "chunks. This can take a few minutes on a CPU.")
    embeddings = embed_texts(model, texts, show_progress=True)

    # Row number i of the saved table belongs to chunk number i in chunks.jsonl
    numpy.save(EMBEDDINGS_FILE, embeddings)
    print("Saved a table with shape", embeddings.shape, "to", EMBEDDINGS_FILE)


if __name__ == "__main__":
    main()
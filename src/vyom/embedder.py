"""Turns text into embeddings (lists of numbers) with a small local model."""

from sentence_transformers import SentenceTransformer

MODEL_NAME = "BAAI/bge-small-en-v1.5"

# This model gives better results when a question starts with this sentence.
# Chunks are embedded without it.
QUESTION_PREFIX = "Represent this sentence for searching relevant passages: "


def load_model():
    """Load the embedding model. The first run downloads it from Hugging Face."""
    return SentenceTransformer(MODEL_NAME)


def embed_texts(model, texts, show_progress=False):
    """Turn a list of texts into a table of numbers, one row per text.

    Each row is scaled to length 1, so the dot product of two rows is their
    cosine similarity: a score from -1 to 1 where higher means more similar.
    """
    return model.encode(
        texts,
        normalize_embeddings=True,
        batch_size=32,
        show_progress_bar=show_progress,
    )


def embed_question(model, question):
    """Turn one question into one row of numbers, using the question prefix."""
    rows = embed_texts(model, [QUESTION_PREFIX + question])
    return rows[0]
"""Small helpers for working with text."""

import re


def split_into_words(text):
    """Turn a text into a list of lowercase words.

    BM25 compares words, so the chunks and the question must be split in the
    same way. Lowercasing makes "Moon" and "moon" count as the same word.
    """
    lowercase_text = text.lower()

    # \w+ matches runs of letters and digits, including letters with accents
    return re.findall(r"\w+", lowercase_text)
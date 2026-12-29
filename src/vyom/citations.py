"""Reads the citation numbers in a model answer and maps them back to chunks."""

import re

from vyom.prompt import NOT_FOUND_TEXT

# Characters the model sometimes uses instead of plain ones. They are written as
# escape codes, so that this file itself stays plain ASCII.

CHARACTER_FIXES = {
    # Wide brackets used around citation numbers
    "\u3010": "[",
    "\u3011": "]",
    # Non-breaking hyphen
    "\u2011": "-",
}# key is the wrong ascii output and the value is what the output should have been

# Matches a number in square brackets, such as [3]
CITATION_PATTERN = re.compile(r"\[(\d+)\]")


def clean_answer_text(answer):
    """Replace unusual bracket and hyphen characters with plain ones."""
    for unusual_character, plain_character in CHARACTER_FIXES.items():
        answer = answer.replace(unusual_character, plain_character)
    return answer.strip()


def is_refusal(answer):
    """Say whether the answer is the fixed 'not found' sentence.

    Capital letters and a missing final full stop are ignored.
    """
    start_of_refusal = NOT_FOUND_TEXT.rstrip(".").lower()
    return answer.strip().lower().startswith(start_of_refusal)


def find_citation_numbers(answer):
    """Return the numbers cited in the answer, in order of first use, without repeats."""
    numbers = []
    for text in CITATION_PATTERN.findall(answer):
        number = int(text)
        if number not in numbers:
            numbers.append(number)
    return numbers


def match_citations(answer, chunks):
    """Map the cited numbers to the chunks we gave the model.

    A number is valid when it is between 1 and the number of chunks. Returns
    a list of valid citations and a list of invalid numbers.
    """
    citations = []
    invalid_numbers = []

    for number in find_citation_numbers(answer):
        if 1 <= number <= len(chunks):
            # Passage numbers start at 1, but list positions start at 0
            chunk = chunks[number - 1]
            citations.append(
                {
                    "number": number,
                    "chunk_id": chunk["chunk_id"],
                    "title": chunk["title"],
                    "heading": chunk["heading"],
                    "url": chunk["url"],
                }
            )
        else:
            invalid_numbers.append(number)

    return citations, invalid_numbers
"""Type a question and get a cited answer. Press Enter on an empty line to quit.

Run from the project folder with: PYTHONPATH=src python scripts/ask.py
"""

from vyom.answerer import answer_question
from vyom.hybrid_search import SearchEngine


def show_answer(result):
    """Print the answer, why it was refused if it was, and the cited sources."""
    print()
    print("Answer:", result["answer"])

    if result["refused"]:
        print("(refused because:", result["refusal_reason"] + ")")
        return

    print("Sources:")
    for citation in result["citations"]:
        print(" ", "[" + str(citation["number"]) + "]", citation["title"], "-", citation["heading"])
        print("     ", citation["url"])

    if len(result["invalid_citation_numbers"]) > 0:
        print("Ignored citation numbers that do not exist:", result["invalid_citation_numbers"])


def main():
    """Load the search engine once, then answer typed questions until an empty line."""
    engine = SearchEngine()
    print("Ready. Type a question, or press Enter to quit.")

    while True:
        question = input("\nQuestion: ").strip()
        if question == "":
            break
        show_answer(answer_question(engine, question))


if __name__ == "__main__":
    main()
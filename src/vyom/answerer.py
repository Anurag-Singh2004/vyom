"""Answers one question: search, prompt, model, citations and the refusal rules."""

from vyom.citations import clean_answer_text, is_refusal, match_citations
from vyom.groq_client import ask_llm
from vyom.prompt import NOT_FOUND_TEXT, SYSTEM_MESSAGE, build_user_message

# How many chunks the model gets to read
CHUNKS_FOR_ANSWER = 5

# If even the best chunk is less similar to the question than this number, we
# refuse without asking the model.
# 0.65 was chosen from the scores in eval/unanswerable.txt and eval/questions.jsonl.
MINIMUM_TOP_DENSE_SCORE = 0.65


def make_refusal(question, reason, chunks, top_score, raw_answer):
    """Build the result for a refused question. It always shows the fixed refusal sentence.

    The reason says why we refused. raw_answer is what the model wrote, or None
    when we never asked the model.
    """
    return {
        "question": question,
        "answer": NOT_FOUND_TEXT,
        "refused": True,
        "refusal_reason": reason,
        "citations": [],
        "invalid_citation_numbers": [],
        "sources": chunks,
        "top_dense_score": top_score,
        "raw_model_answer": raw_answer,
    }


def get_passages(engine, question, method):
    """Return the chunks the model will read, found with the chosen search method."""
    if method == "hybrid":
        return engine.search_hybrid(question, CHUNKS_FOR_ANSWER)
    if method == "dense":
        return engine.search_dense(question, CHUNKS_FOR_ANSWER)
    raise ValueError("method must be 'hybrid' or 'dense'")


def answer_question(engine, question, method="hybrid"):
    """Answer a question using only the retrieved chunks, or refuse.

    The method decides which search finds the passages: "hybrid" or "dense".
    There are three reasons to refuse: the best chunk is too weakly related,
    the model says it found nothing, or the model answers without any valid citation.
    """
    # The dense score of the best chunk tells us how related the best evidence is
    top_score = engine.search_dense(question, 1)[0]["score"]
    chunks = get_passages(engine, question, method)

    if top_score < MINIMUM_TOP_DENSE_SCORE:
        return make_refusal(question, "weak_evidence", chunks, top_score, None)

    raw_answer = ask_llm(SYSTEM_MESSAGE, build_user_message(question, chunks))
    answer = clean_answer_text(raw_answer)

    if is_refusal(answer):
        return make_refusal(question, "model_found_nothing", chunks, top_score, raw_answer)

    citations, invalid_numbers = match_citations(answer, chunks)
    if len(citations) == 0:
        # An answer we cannot link to any source breaks our own rule, so we do not show it
        return make_refusal(question, "no_valid_citation", chunks, top_score, raw_answer)

    return {
        "question": question,
        "answer": answer,
        "refused": False,
        "refusal_reason": None,
        "citations": citations,
        "invalid_citation_numbers": invalid_numbers,
        "sources": chunks,
        "top_dense_score": top_score,
        "raw_model_answer": raw_answer,
    }

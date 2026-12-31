"""Counts and prints the results of the answer evaluation."""

from vyom.answer_metrics import ANSWERED_NOT_GROUNDED, WRONGLY_REFUSED


def count_values(rows, key):
    """Count how often each value appears under one key in a list of rows."""
    counts = {}
    for row in rows:
        value = row[key]
        counts[value] = counts.get(value, 0) + 1
    return counts


def summarize(real_rows, unanswerable_rows):
    """Turn the rows of one method into the numbers we report."""
    refused_count = 0
    for row in unanswerable_rows:
        if row["refused"]:
            refused_count = refused_count + 1

    return {
        "real_question_count": len(real_rows),
        "real_label_counts": count_values(real_rows, "label"),
        "unanswerable_question_count": len(unanswerable_rows),
        "unanswerable_refused": refused_count,
    }


def print_summary(method, summary, real_rows, unanswerable_rows):
    """Print the numbers of one method, and the cases we should read by hand."""
    print()
    print("Method:", method)
    print("  Real questions:", summary["real_question_count"])
    for label, count in summary["real_label_counts"].items():
        print("   ", label, count)
    print(
        "  Unanswerable questions refused:",
        summary["unanswerable_refused"],
        "of",
        summary["unanswerable_question_count"],
    )

    print("  To read by hand:")
    for row in real_rows:
        if row["label"] in [ANSWERED_NOT_GROUNDED, WRONGLY_REFUSED]:
            print("   ", row["label"], "|", row["question"])
    for row in unanswerable_rows:
        if not row["refused"]:
            print("    answered an unanswerable question |", row["question"], "->", row["answer"][:150])
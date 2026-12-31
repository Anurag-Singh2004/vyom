# Changes made to the test questions

The expected answers of some questions were corrected after looking at results.
The search and the model were not changed by any of these edits. Each change
makes the expectation match what the Wikipedia article says.

Before the first run on all 41 questions:
- Question 12: phrase changed to the article's wording ("Father of Indian space program").
- Question 38: phrases changed to "SLV-3" and "first satellite launch vehicle".
- Question 40: phrase changed from "Bengaluru" to "Bangalore", the article's spelling.

After looking at search or answer results:
- Question 18: expected titles widened to include "Chandrayaan programme", and two phrases added,
  because the answer is also in that article.
- Question 22: phrase "rocket C25" added, because the article does not write "PSLV-C25".
- Question 23: title "Chandrayaan-1" added, because its article also states the date.
- Question 27: title "LVM3" added, because that article also answers the question.
- Question 29: phrase "commercial and marketing arm" added, as the article words it.

Reviewed and not changed:
- Question 38: the answer was supported by a passage from the Satish Dhawan article, but the
  expected passage in Kalam's own article was not retrieved. The test is correct, and the
  result stays "answered_not_grounded" because the miss is in retrieval.

# Guide for readers

You get `reader_sheet.csv`: real Nepali sentences. Please work alone; do not discuss with the other reader until both are done.

1. In `corrected_by_reader`, write the whole sentence as it should be written under the **Kalebung Prastavana** (book: कालेबुङ प्रस्तावना र यसका आधारहरू, resolutions pp.25-30, other rules pp.52-59).
2. If the sentence is already correct, write `=` . An empty cell means "not read yet" and is not scored.
3. Change spelling and word joining or separation only. Do not improve style, word choice, word order or punctuation.
4. If you are unsure, leave that word as it is and say why in `unsure_or_notes`.
5. If you think the book itself is unclear or inconsistent at some point, note the page.
6. You need not type invisible joiners (linear conjuncts); they are not scored here.

The computer's answers are deliberately not shown to you.

## Scoring (project side)

    python3 score.py system_key.jsonl reader1.csv reader2.csv

Keep `system_key.jsonl` away from readers until they finish. The sample is half sentences the engine changed and half it did not, so the overall figure is not a rate for ordinary text. Report the two halves separately.

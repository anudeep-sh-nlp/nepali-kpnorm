# Evaluation report, kpnorm 0.2 (5 December 2026)

## What was checked

| Check | Result | What it shows |
|---|---|---|
| Listed corrections set to apply | 318/318 | The engine does what the rule files say. Not accuracy: rules and tests share a source. |
| Protected words and phrases unchanged | 732/732 | Book words marked correct survive. |
| Second run changes nothing | 343/343, and on the whole real-sentence file | Stable. |
| One round already stable; full repeat run | 2,287/2,287 each | Rule words, protected words, constructed and real sentences. |
| Verb splitting cases | 7/7 | Written by me after finding the fault. |
| Event positions point at whole input words | 804/804 (793 without dictionary) | |
| Constructed context and sentence cases | 16/16 and 25/25 | Written by me, several after finding errors. |
| Hindi, Marathi, English, link, abbreviation samples | 7/7 left alone | A tiny sample. |
| Patterns against protected and target words | 0 of 705 changed | |
| Rule files | 382 corrections (37 printed as wrong in the book, the rest inferred from its correct forms), 720 protected words, no conflicts | |
| Old project code on the 318 apply rows | 127 fixed | A comparison on my list only, so it favours the new engine. |

Figures are the same for tests with and without the dictionary.

## Run on real sentences (Common Voice Nepali, 1,157 sentences judged Nepali)

With the dictionary: 210 sentences changed, 249 changes (28 of them only the linear conjunct), 115 suggestions.
Without it: 249 changes, 105 suggestions. 42 of the changes are verb splits (p.52 and p.30).
A verb split that needed two steps in 0.1 now counts as one change.

## Errors found and fixed during this work

| Found by | Error | Fix |
|---|---|---|
| Real sentences | Sentences ending in the Nepali particle है were treated as Hindi and skipped | Removed है from the Hindi markers |
| Real sentences | समर्थन became समर्थन् | Halant pattern narrowed to verb forms in ्छन |
| Real sentences | बैंक would become बैँक | Dictionary chandrabindu check now changes only a final dot |
| Model review | Short numerals तिन, बिस, तिस were changed although p.45 does not reject them | Suggestion only |
| Model review | हंसी (female swan) could become हँसी | Suggestion only |
| Model review | जून (June) changed to जुन | Suggestion only |

The first three show that book-derived tests miss errors that ordinary text exposes. More will remain.

## Not proven

1. **Accuracy.** No human has judged any output. No precision or recall is claimed.
2. **Coverage.** Mostly listed words. Words the book does not list, and most inflected forms, pass through unchanged.
3. **Inferred wrong forms.** Most "wrong" spellings were derived by me from correct examples.
4. **Context cues** and the **language guard** word lists are my engineering, not the book's. The guard is untested on large Hindi or mixed text.
5. **Verb joining and splitting** patterns are untested beyond constructed cases and one small file.
6. **Resolution 15** (adjective and noun apart) covers listed pairs only; there is no part-of-speech tagging.
7. **Rules for pp.52-59 and resolutions 3, 4, 9, 10, 14-17** have not had the independent review the first nine had.
8. **Known risks:** लाई joined when it is a verb ("having put on"); जून meaning moon is now only suggested; भाई to भाइ follows p.53 and affects a very common spelling.
9. Common Voice sentences are short and mostly clean. Web text will be harder.

## How to get a real figure

Give `eval/reader_sheet.csv` (200 sentences) to two Nepali readers with `eval/READER_GUIDE.md`, then run `eval/score.py`.
The scorer was checked by feeding it the system's own output (scores 1.0) and the unchanged originals (no change counted right).

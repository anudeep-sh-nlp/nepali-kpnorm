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

## Gold-sheet audit: one reader, 140 of 200 sentences (7 December 2026)

Method: `eval/audit_gold.py reader_sheet_completed.csv OUT` matches the 200 sheet rows to `eval/system_key.jsonl` by `original`
(200/200 matched, no duplicates; the sheet has no id column, so an id-mapped copy is kept as `eval/reader_sheet_completed.csv`),
re-runs the current engine and writes a per-sentence diff. `eval/score.py` now (a) scores one edit per word when a replaced block
has equal length (merging neighbouring edits understated both precision and recall; `--blocks` restores the old method) and
(b) treats `ऱ्` (U+0931) and `र्` + ZWJ as one glyph. The reader wrote `ऱ्` in 7 of 7 cases.

**Caution on these numbers.** Several rules below were changed after reading this same sheet (D8). The "after" figures are therefore
a fit to the sheet, not a held-out measurement. One reader; the sample is stratified (100 changed, 100 unchanged), so none of it is a
corpus rate.

| | before D8 (engine at 0.2) | after D8 |
|---|---|---|
| Old block-merging scorer | precision 0.563, recall 0.251 | not rerun |
| Per-word scorer, changed stratum | precision 0.711, recall 0.410 | precision 0.798, recall 0.429 |
| Per-word scorer, all 140 read | precision 0.711, recall 0.279 | precision 0.800, recall 0.297 |

Reader edits, 228 in all: 167 orthographic, 55 lexical, 6 punctuation. Lexical edits (भाको → भएको, रैछ → रहेछ, फिलिम → चलचित्र,
गल्ती → भूल, सिनेमा clause reordering, पारो/परो colloquial forms) and dropped or added `।` are out of scope and are not counted against the engine.
The reader's own notes call several of them out of scope.

### Why KP-G15 "disagreed": it did not
Of 28 applied `हरु → हरू` changes the reader's text has `हरू` in all 28. Five were flagged only because the reader also fixed another part
of the same word (बैज्ञानिक → वैज्ञानिक, श्रोत → स्रोत, तपाई → तपाईँ, यहा → यहाँ). G15 has 0 false positives on this sheet; the gaps were
in neighbouring stems. That produced three of the new rows (तपाई, श्रोत; चाहिँ for the same reason from another row).

### KP-R17: book vs reader
Book, p.52, item 4: "जानु पर्छ, हुनु थियो, सक्नु हुन्छ; जान सक्छ, पर्न सक्छ, हिँड्न लाग्यो; छुट्ने छ, उठ्ने छ, नाच्ने हुँदा" are written apart.
Of 12 applied splits on the sheet, 1 matches the reader's text word for word.

| Group | Rows | Reader | Book | Decision |
|---|---|---|---|---|
| Honorific `-नुहुन्छ` (हुनुहुन्छ x4, भन्नुहुन्छ) | 6 | solid, 6 of 6 | p.52 shows only `सक्नु हुन्छ`; no honorific example | **Conflict.** Not changed to solid; the split becomes `suggest` (D8). The honorific and non-honorific readings are one string, so it is undecidable from the word. |
| Non-honorific `गर्नुपर्छ`, `बनाउनुपर्नेछ`, `बढ्नुपर्ला`, `गर्नुपऱ्यो` | 4 | solid | p.52 `जानु पर्छ`, `छुट्ने छ` apart | **Book wins, rule unchanged.** The reader is not consistent: the same reader splits `गर्नु पऱ्यो`, `चल्नु पर्थ्यो`, `खोज्नु पऱ्यो`, `हेर्नु पर्ला`. Logged as a book-vs-reader conflict. |
| `गर्नुपर्यो` → reader `गर्नु पऱ्यो` | 1 | split | split | Agreement on the split; only `पर्यो` vs `पऱ्यो` differs (see below). |

Effect on the Common Voice file: 14 honorific splits (`हुनु हुन्छ`) are now suggestions and the text stays `हुनुहुन्छ`.

### Other confirmed false positives and conflicts
* **R12, 2nd person.** `रामलाई चिन्छौं तिमीले?` → reader `चिन्छौ`; the engine wrote `चिन्छौँ`. Chandrabindu marks the 1st person plural; a 2nd-person subject takes `-छौ`. Fixed: with a 2nd-person pronoun in the sentence (तिमी, तिम्र-, तँ) R12.a/b and the listed rows भन्छौं, गर्छौं, सुन्छौं only suggest (D8). R12 agreement on the sheet: 14/15 → 17/17. A subject-less `भन्छौं` still applies, as p.47 lists it; this is open (Pro-drop).
* **R12.c suggested a wrong target.** `चाहीं` → suggested `चाहीँ`; the book prints `चाहिँ` (p.47) and the reader wrote `चाहिँ` four times. Rows added: चाहीं, चाहीँ → चाहिँ.
* **KP-G16 `अरु → अरू`** (book p.56 prints अरू): reader agreed once, left `अरु` twice. Book wins, no change; reader inconsistent.
* **`तपाई` without any marker** was untouched; the book prints `तपाईँ` (p.56) and the reader wrote it 5 times. Row added. (`तपाईं` was already respelled.)
* **`श्रोत`** → `स्रोत` (p.33 prints स्रोतबाट; reader agrees). Row added to KP-R01.
* **Not changed, logged:** `दाई → दाइ` (reader, 8 rows) is a homograph (दाई "nurse", दाइ "elder brother"), so a context cue is needed first.
  `काठमाडौं बाट`: the join agrees, the reader also wrote `काठमाडौँ`; this stays a suggestion.
* **`पर्यो` vs `पऱ्यो`.** The reader writes `ऱ्` for the r-with-y conjunct (7 of 7); the engine and rule files leave `र्य`, `र्‍य` and `ऱ्य` untouched. Whether to add the ZWJ/`ऱ` form after verbs is open (AMBIGUITIES.md).
* **Remaining recall gap (not rule errors):** 161 reader edits are not made by the engine, of which 111 orthographic (e.g. नानिले → नानीले, सम्पुर्ण → सम्पूर्ण, अत्याधिक → अत्यधिक, शिवरात्री → शिवरात्रि, सन्यास → संन्यास). These are words the rule files do not list and no pattern covers;
  each needs a book page before it becomes a row. They are candidates, not findings.

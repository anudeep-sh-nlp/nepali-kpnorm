# Decision log

| Date | Who | Decision |
|---|---|---|
| 3 Dec | Anudip | Linear conjunct form is the target (D3). |
| 3 Dec | Anudip | Every ambiguous word is judged from the sentence and its neighbours; if undecided, unchanged. |
| 3 Dec | Anudip | Plan changes approved: web pre-stage, two-person checked set, baselines, lemma lexicon, learned model only ranks licensed changes, open release once rights allow. |
| 5 Dec | Anudip | Do the work end to end; other models may support judgment; no claims of being first; aim at something that works and serves. |
| 5 Dec | Claude, default | Later stages built before earlier ones were approved; everything marked unverified. |
| 5 Dec | Claude, default | D1 follow the book on honorific verbs (हुनु हुन्छ apart). D2 keep writers' abbreviations. D4 treat the p.58 "long इ" heading as a misprint. D5 accept both spellings of अन्ताराष्ट्रिय. D6 leave digits. पूरा, आबाज suggestions. |
| 5 Dec | Claude, after review | Numerals: only ऊ is changed; तिन, बिस, तिस are suggestions (p.45). Context cues stay, but only to report. |
| 5 Dec | Claude | In the newer rule batches, a "wrong" form that is also a dictionary headword is suggestion only (17 rows). |
| 5 Dec | Anudip | Asked for the work to be carried through without repeated asking, after the fixes and a Sanskrit candidate list were proposed. |
| 5 Dec | Claude, default | Sanskrit matches are unconfirmed candidates in a separate file (non-commercial licence); the engine does not read it. |

## Waiting for Anudip

1. **Linear conjuncts.** pp.48-49 encourage the linear form and call both shapes alternatives; p.48 warns against insisting where stacking causes no trouble. D3 is kept. Applying it adds an invisible character that can break search; `--no-linear` switches it off. Keep it on by default?
2. **Numerals.** Confirm suggestion-only for तिन, बिस, तिस.
3. Words long by polite usage (p.28); chandrabindu in surnames such as प्रसाईं.
4. Rights for the book, the dictionary and the dissertation before public release.

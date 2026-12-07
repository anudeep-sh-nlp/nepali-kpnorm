# Change log

## 0.3.1, 7 December 2026
- D9: KP-R17 `-नु + हुन्छ/हुन्थ्यो` applies again (professor's ruling).
- KP-RA: -यौ, -यौँ; RA.d (-यौं → -यौँ, person-guarded). on_raw patterns honour person_sensitive.
- NOTICE and README: attribution wording, no "permission pending".

## 0.3.0, 7 December 2026
- New rule file kp_rules_RA.yaml (KP-RA, Rai, Sharma & Sinha 2026; Muller 2005): ऱ् to र्+ZWJ, word-initial र्य, verb-final eyelash-ra with morphology guards. audit_rules accepts an external source for non-book rules.
- KP-R12: three redundant -छौं rows removed; R12.a with the 2nd-person guard covers them.
- तमिलनाडु (foreign place name) is suggest only.
- BIS stress test (6,170 sentences, all green) and 80 derived sentence tests (tests/test_bis.py, tests/bis_cases.jsonl); the BIS .xlsx stays out of the repo and wheel.
- kp_context.yaml `join_cues`: abbreviation tail, unit after a number and को "who" silence R14 join suggestions.
- Visual audit complete: 5 page citations corrected, 2 rows demoted to suggest.
- Gold-sheet audit (docs/EVALUATION.md): eval/audit_gold.py; eval/score.py scores per word and canonicalises ऱ्; id-mapped eval/reader_sheet_completed.csv.
- D8: R17 honorific `-नु हुन्छ` suggest only; R12 2nd-person cue; rows चाहिँ, तपाईँ, स्रोत. CV: 19 lines change, all intended; cv_out.txt/cv_trace.jsonl regenerated.
- D7a (G20): भगवान -> भगवान् is `apply`; भाग्यवान stays `apply`; the other name-capable forms stay `suggest`.
- License: Apache-2.0 (`LICENSE`, `license` field in pyproject.toml) with `NOTICE` for Common Voice (CC0), Bhashini data and the book (permission pending). Wheel checked: engine, rules, LICENSE, NOTICE only.
- Engine: suffix peeling takes up to two endings and knows `पर्तिर`, `बमोजिम`, `अनुसार` (p.50). One CV change: `तपाईंहरूसँग -> तपाईँहरूसँग`; cv_out.txt and cv_trace.jsonl regenerated.
- Rules: KP-G19 rows गर्मी, तर्क, सर्प now cite p.59 (were p.58). eval/locate_rules_in_scan.py added (candidate finder for visual page checks).
- Packaging: pyproject.toml (Python >= 3.9, only dependency pyyaml, `kpnorm` console script, rules installed under share/kpnorm/rules). CLI finds its rules next to the source or in the installed copy; `--version` added. No license field yet: rights are open (DECISIONS item 4).
- CI: .github/workflows/ci.yml (Python 3.9-3.13) runs eval/green_gate.sh and an install smoke test.
- eval/green_gate.sh: single entry point for the whole gate.
- kp_context.yaml: 25 new sentence-level tests (41 total); engine test now also checks the reported status.
- Engine: Markdown code spans and Windows paths are protected from respelling.
- Tests: 38 adversarial Unicode cases and 149 property checks (NFC/NFD, ZWJ/ZWNJ, split matras, debris, protected spans, numerals, punctuation, other scripts).
- eval/metrics.py: change rate per 1,000 words, rule-coverage distribution, idempotency / no-op / offset gate.
- KP-R14: `not_hosts` list stops join suggestions after copulas, particles and postpositions (suggestions on CV 105 -> 98).
- tests/cv_trace.jsonl and cv_out.txt regenerated (cv_out.txt text identical).
- Trace: fixed no-op `apply` events (KP-G19 rows that differ from their target only by a ZWNJ fired on already-clean words). Second-run apply events on CV: 11 -> 0.
- D7 (G20): महान, बलवान, गुणवान now `suggest`; आशावान, आस्थावान, आयुष्मान added as `suggest`; सम्राट and new rows भगवत, उपनिषद, पार्षद, संवत are `apply`.
- Engine: rule field `suffix_policy: suggest` (used by KP-G20) so a final halant is not applied to suffixed forms (संसदमा was becoming संसद्मा).
- eval/audit_rules.py: citation and example audit for all rule files.
- Rules: `pattern_tests` added to KP-G10, G11, G15, G19, G20 (pp.55, 56, 58, 59); no engine or rule behaviour changed.
- tests/test_engine.py: new group "pattern tests" runs every `pattern_tests` row through `Rules.word` (60/60); a row may be met by an applied change or a reported suggestion.
- Docs: stability set is 2,287 inputs of which 1,146 are `cv_ne.txt` lines.

## 0.2, 5 December 2026
Prompted by checking suggestions from Gemini that Anudip passed on.
- Trace: word numbers stay correct through joins and splits; each event now has character positions and the original text.
- Verb splitting: stems ending in -ाउ (बनाउ, पठाउ, पुर्‍याउ), पि and पिउ are handled; a split-off part that is itself solid is split too (बनाउनुपर्नेछ gives बनाउनु पर्ने छ).
- Word rules run until the word stops changing, so one round is stable (it was not for तपाईंहरुलाई and दिदिहरु).
- Tests added: verb splitting, one-round stability and event positions, on 2,287 inputs.
- research/: Sanskrit headword test and candidate-list builder.

## 0.1, 5 December 2026
- Rules added: resolutions 3, 4, 9, 10, 14, 15, 16, 17 and the rules of pp.52-59. All 17 resolutions now have a rule file entry.
- Engine, tests, reader sheet, scorer and local demo added.
- Independent review of resolutions 1, 2, 5-8, 11-13 by a second Claude model (docs/REVIEW_1.md, 27 findings). Same model family, so it can share my mistakes.
  - Accepted: numerals (1), context cues (6-8), evidence labels (3, 9, 11, 25), R13 definition (4), notes (10, 12, 14, 17, 26), added words (13, 15, 27), जून (16).
  - Already covered when the report arrived: resolutions 3, 4, 9, 10 (20-22, 24), joiner-blind protection (5), final-dot limit on the dictionary check (18, partly: no origin check yet).
  - Not changed: automatic linear conjuncts (2), pending Anudip, because it is his decision D3.
- Fixes from real sentences: Nepali है, समर्थन, बैंक.

## Before 0.1
- 1-3 December: audit of the old code, charter, first rule batches, context rules.

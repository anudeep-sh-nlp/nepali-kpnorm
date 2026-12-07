# CLAUDE.md — Autonomous Computational Linguistics Constitution for `kpnorm`

## Mission
Build `kpnorm` into the most accurate, transparent, rule-traceable, open-source Nepali orthographic normalizer and morphological preprocessing layer—serving the Nepali-speaking community, researchers, and humanity.

## Authority Hierarchy (Lower Number Wins)
1. **Kalebung Prastavana** (1st ed., Feb 2017, ed. Sanjay Bista): Resolutions 1–17 (pp. 25–30), Bases (pp. 31–52), Additional writing rules (pp. 52–59).
2. **Nepali Brihat Shabdakosh** (spelling anchor only, when supplied via `--lexicon`; never bundle copyrighted lexicon data in the repo).
3. **Balaram Prasain (2011/2012)** dissertation (`foma` morphology).
4. **Reference manual & rule inventory** in `rules/`.
5. **Existing code/tests** (never carry over a rule without an explicit source + page citation).

## Hard Linguistic & Engineering Invariants
- **100% Rule Traceability:** Every `apply` or `suggest` event must cite a rule ID and page number. Zero un-cited heuristic respellings.
- **100% Idempotency:** `kpnorm(kpnorm(x)) == kpnorm(x)` on all texts. The stability set is 2,287 inputs = 1,146 Common Voice lines in `tests/cv_ne.txt` + 1,141 rule-derived/constructed inputs built in `tests/test_engine.py`. Never describe `cv_ne.txt` as having 2,287 lines.
- **Zero Silent Guesswork on Ambiguity:** Homographs and context-dependent forms (`बिस`, `को`, `पछि`, etc.) must use `kp_context.yaml` or emit `suggest`/`abstain`—never silently overwrite when context is undecidable.
- **Unicode & Script Discipline:** Normalize broken two-piece vowels and invisible debris, preserve meaningful ZWJ/ZWNJ, never corrupt URLs, emails, hashtags, or non-Nepali sentences.
- **Rights Hygiene:** Keep `tests/cv_ne.txt` (CC0) and open-source code strictly separated from copyrighted dictionary/book assets.
- **Deterministic Green Gate:** `bash eval/green_gate.sh` runs everything below (CI runs the same script). Never commit or open a PR unless ALL checks pass:
  - `python3 tests/test_engine.py` (0 failures)
  - `python3 rules/kp_context.py rules/kp_context.yaml` (all pass)
  - Idempotency & trace-offset integrity on `tests/cv_ne.txt`

## Engineering Invariants Learned
- Every rule file that defines `patterns` must also define `pattern_tests` (in/out pairs, including must-not-change rows). `python3 eval/audit_rules.py rules/kp_rules_*.yaml` must report 0 problems.
- A `pattern_tests` row may describe a `suggest`-level result; the engine leaves the text unchanged and reports the suggestion. Test with the real engine (`Rules.word`), not the regex alone.
- Page citations must be checked against the scan (for book pages 25 and up, page p is on PDF page floor(p/2)+1 in `kalebung_prastavana.pdf` (checked at pp.50, 55, 59; the PDF is image-only, no text layer; the earlier "+2" formula was wrong)).
- An `apply` or `suggest` event must have before != after, and a second pass over any output emits zero `apply` events (tests: "no-op events", "second pass emits no apply event").
- Never commit the scan, its page images or OCR text of it (derived from the copyrighted book). OCR is only a locator; confirm a spelling or page by eye at >= 300 dpi before logging a discrepancy (a 120 dpi misread of `घैयाबारी` was caught this way).
- A stem respelling may be propagated through endings only if the rule is position-independent; position-dependent rules (final halant, G20) use `suffix_policy: suggest`.
- After any change, `tests/cv_out.txt` must equal the current CV output unless the change is intended and logged.

## Self-Improvement Protocol (After Every Cycle)
1. Inspect what failed, what edge cases surfaced, and what assumptions were wrong.
2. Log reusable linguistic or Unicode discoveries in `LEARNINGS.md` (with examples and rule citations).
3. Log genuine cross-authority conflicts or undecidable linguistic cases in `AMBIGUITIES.md` (do NOT guess).
4. Add regression test cases to `tests/` for every bug fixed or edge case discovered.
5. Update `TASKS.md` checkboxes accurately before exiting.

- BIS data (bis_pos_tagged_addn.xlsx): derived sentences only in tests/bis_cases.jsonl; never commit or package the .xlsx (checked by `unzip -l` on the wheel). BIS tags are automatic and noisy: read the sentence before trusting a tag.
- A cue in kp_context.yaml may only silence or downgrade; it never creates an apply.

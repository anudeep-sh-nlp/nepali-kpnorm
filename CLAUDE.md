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
- **100% Idempotency:** `kpnorm(kpnorm(x)) == kpnorm(x)` on all texts, including all 2,287 sentences in `tests/cv_ne.txt`.
- **Zero Silent Guesswork on Ambiguity:** Homographs and context-dependent forms (`बिस`, `को`, `पछि`, etc.) must use `kp_context.yaml` or emit `suggest`/`abstain`—never silently overwrite when context is undecidable.
- **Unicode & Script Discipline:** Normalize broken two-piece vowels and invisible debris, preserve meaningful ZWJ/ZWNJ, never corrupt URLs, emails, hashtags, or non-Nepali sentences.
- **Rights Hygiene:** Keep `tests/cv_ne.txt` (CC0) and open-source code strictly separated from copyrighted dictionary/book assets.
- **Deterministic Green Gate:** Never commit or open a PR unless ALL checks pass:
  - `python3 tests/test_engine.py` (0 failures)
  - `python3 rules/kp_context.py rules/kp_context.yaml` (all pass)
  - Idempotency & trace-offset integrity on `tests/cv_ne.txt`

## Self-Improvement Protocol (After Every Cycle)
1. Inspect what failed, what edge cases surfaced, and what assumptions were wrong.
2. Log reusable linguistic or Unicode discoveries in `LEARNINGS.md` (with examples and rule citations).
3. Log genuine cross-authority conflicts or undecidable linguistic cases in `AMBIGUITIES.md` (do NOT guess).
4. Add regression test cases to `tests/` for every bug fixed or edge case discovered.
5. Update `TASKS.md` checkboxes accurately before exiting.

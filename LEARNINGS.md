# LEARNINGS.md — Compounding Agentic & Linguistic Memory

> Appended automatically after each autonomous run. Never delete verified entries; supersede them with dates and rule citations.

- **2026-12-05 (Baseline):** `kpnorm 0.2` passes 318/318 listed corrections, 343/343 second-run stability, 732/732 protected words, 16/16 context cases, and 2,287/2,287 Common Voice idempotency checks without an external dictionary loaded.
- **2026-12-07 (Rule audit, Phase 1 task 1):** `eval/audit_rules.py` (new) checks every rule file: rule id, page citation inside pp.25-59, a page on every correction, examples present, and `pattern_tests` wherever `patterns` exist. Result: all 6 files had ids, pages and examples; the 5 regex rules of pp.52-59 (KP-G10, G11, G15, G19, G20) had no `pattern_tests`. Added 21 tests, including must-not-change rows (`ज्यूज्यू`, `मीन्`, `हरु` alone, `शङ्‌का` linear ZWNJ, `लाञ्छन`). Pages 55, 56, 58, 59 confirmed visually in the scan.
  - **Trap:** the old checker (`kp_check_rules.py`) applied `suggest` patterns too, so the R12 row `हजारौं -> हजारौँ` passed there but the engine (correctly) leaves it unchanged and only suggests. `tests/test_engine.py` group 10 now accepts applied-or-suggested.
  - **Trap:** the CV set is 1,146 lines. The repeated "2,287" is 1,141 rule/constructed inputs + 1,146 CV lines (fixed in `CLAUDE.md`).
  - 280 of the `apply` corrections carry `evidence: derived` (rule-level inference, not a book example) with a page. Count by file: R14/15/17 29, R1/2/5/6 11, R3/4/9/10/16 47, R7/R12 27, R8/11/13 26, pp.52-59 140. These are the next place to look for over-application.
  - Gate at end of run: test_engine 0 failures (pattern tests 60/60, stability 2287/2287, offsets 793/793), kp_context 16/16, CV output byte-identical to `tests/cv_out.txt`.

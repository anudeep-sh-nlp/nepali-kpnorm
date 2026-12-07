# TASKS.md — Autonomous Roadmap (`kpnorm` 0.2 -> 1.0)

Work from top to bottom. Pick ONE bounded task per autonomous run, verify against the green gate, update `LEARNINGS.md`, and check off the box only when tests pass.

## Phase 1: Rule Audit & Edge-Case Hardening
- [x] Mechanical audit: every rule has id, page citation (25-59), a page per correction, examples; every `patterns` rule has `pattern_tests` (`eval/audit_rules.py`, 2026-12-07).
- [ ] Visual page audit (partial, 2026-12-07). OCR-located on the cited page: 224/282 `derived` apply rows and 27/37 `stated` apply rows (`eval/locate_rules_in_scan.py`); that is a locator, not a reading. Read by eye and confirmed: pp.32, 35, 41, 44-47, 50, 54-56, 58, 59 (all `stated` rows that OCR missed, the 6 `other_page` and 33 `not_found` derived rows). Found and fixed: G19 pages (58 -> 59). Remaining: read the remaining `on_page` rows' pages (pp.26-31, 36-40, 42-43, 48-49, 51-53, 57) against their rows.
- [x] KP-G20 `-वान्` split resolved by D7 (2026-12-07); open: भाग्यवान, suffixed forms (AMBIGUITIES.md).
- [x] (2026-12-07) Expand `tests/test_engine.py` with adversarial Devanagari Unicode tests (NFC/NFD, ZWJ/ZWNJ in conjuncts, split matras, chandrabindu vs. shirbindu, punctuation/numerals).
- [x] (2026-12-07) Audit `rules/kp_context.yaml` for high-frequency Nepali homographs and postposition/verb-splitting boundaries; add 20+ sentence-level disambiguation tests.

## Phase 2: Computational Linguistics & Morphology Depth
- [x] (2026-12-07, see LEARNINGS) Profile `tests/cv_ne.txt` (1,146 Common Voice lines) trace output (`tests/cv_trace.jsonl`) to identify false positives, abstentions, and uncategorized inflections; document findings in `LEARNINGS.md`.
- [x] (2026-12-07; "Class B/C" is undefined in the repo, read as the INFLECT suffix boundary) Improve morphological suffix/postposition boundary handling in `engine/kpnorm.py` while maintaining 100% second-run idempotency.
- [x] (2026-12-07) Add automated telemetry script (`eval/metrics.py`) computing change rate per 1,000 words, rule-coverage distribution, and idempotency verification.

## Phase 3: Open-Source Packaging & Community Release
- [x] (2026-12-07) Add `pyproject.toml` with clean CLI entry point (`kpnorm`), Python 3.9+ typing, and zero external runtime dependencies beyond `pyyaml`.
- [x] (2026-12-07) Add `eval/audit_rules.py` to CI (via `eval/green_gate.sh`).
- [x] (2026-12-07; written and mutation-tested locally, not yet run on GitHub) Add GitHub Actions CI (`.github/workflows/ci.yml`) running `test_engine.py`, `kp_context.py`, and `cv_ne.txt` idempotency on every push/PR.

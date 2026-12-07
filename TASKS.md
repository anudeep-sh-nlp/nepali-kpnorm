# TASKS.md — Autonomous Roadmap (`kpnorm` 0.2 -> 1.0)

Work from top to bottom. Pick ONE bounded task per autonomous run, verify against the green gate, update `LEARNINGS.md`, and check off the box only when tests pass.

## Phase 1: Rule Audit & Edge-Case Hardening
- [x] Mechanical audit: every rule has id, page citation (25-59), a page per correction, examples; every `patterns` rule has `pattern_tests` (`eval/audit_rules.py`, 2026-12-07).
- [x] (2026-12-07) Visual page audit: every cited page read by eye against its rows (pp.26-59). Fixed: शहर/शहीद p.34→27, राष्ट्रीय p.57→58 (explicit exception), प्रतिक्षा/समिक्षा p.57→32, परिक्षा/निरिक्षा demoted to suggest (no printed example). ZWNJ in सङ्‌का-type rows cannot be seen in print; they follow p.29 item 13 (linear form).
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

- [x] (2026-12-07) Class C context cues + BIS stress test: join_cues in kp_context.yaml, tests/test_bis.py (80 sentences), eval/stress_bis.py; metrics in LEARNINGS.
- [x] (2026-12-07) Gold-sheet audit (docs/EVALUATION.md), D7a/license, visual audit.
- [x] (2026-12-07) तमिलनाडु demoted to suggest; BIS test + stress re-run.
- [x] (2026-12-07) R12: redundant -छौं word rows removed in favour of R12.a + 2nd-person guard.
- [x] (2026-12-07) KP-RA module: ऱ canonicalization, word-initial र्य, morphological eyelash-ra with tatsama protection; tests in test_engine, test_bis.
- [x] (2026-12-07) D9: R17 -नु + हुन्छ/हुन्थ्यो back to apply; KP-RA -यौ/-यौँ; NOTICE/README attribution; version 0.3.1.

---
name: kpnorm-self-improve
description: Autonomous computational linguistics & self-improvement loop for kpnorm cloud scheduled tasks.
---
# kpnorm Self-Improvement Cycle (Cloud Native)

1. Read `CLAUDE.md`, `TASKS.md`, `LEARNINGS.md`, `AMBIGUITIES.md`, and `docs/DECISIONS.md`.
2. Run `python3 tests/test_engine.py` and `python3 rules/kp_context.py rules/kp_context.yaml`.
3. Pick ONE unchecked task from `TASKS.md`. Cross-check `kalebung prastavana.pdf` page citations before writing any rule.
4. Implement changes + adversarial Devanagari Unicode/context tests.
5. Verify the full green gate (`test_engine.py`, `kp_context.py`, and `tests/cv_ne.txt` second-run idempotency).
6. Never guess on cross-authority conflicts: log them to `AMBIGUITIES.md` and keep `suggest`/`abstain`.
7. Before finishing, append new linguistic/engineering insights to `LEARNINGS.md`, sharpen `CLAUDE.md` if needed, check off the completed task in `TASKS.md`, and push to a `claude/` branch for review.

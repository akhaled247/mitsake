# Session 201 - M-series registry and continuation audit

## Verified state

- M-368 remains a completed diagnostic with its frozen regret gate failed: treatment-minus-control regret `+0.25`, game-cluster 95% CI `[0.0, 0.75]`; no strength or promotion claim.
- M-369 remains preregistered and implemented, with all frozen hashes matching. Fresh observation seeds `20266479-20266518` remain unused. No collection command was started in this session.
- M-370 remains a limited Bernoulli source-rule audit; its findings do not establish Macondo/Scrabble false-prune behavior.
- `EXPERIMENT_REGISTRY.md` now indexes M-368, M-369 and M-370 with explicit diagnostic/pending scope. The registry addition is the only new change in this session.
- Champion, EX-182, M-301 seal, production defaults, and routing remain unchanged. Pre-existing dirty work was preserved.

## Continuation

Resume with M-369 exactly as preregistered in `experiments/M-369_protected_broad_screen_preregistration.md`: collect the full 40-game M-357 `macondo-simming` cohort on seeds `20266479-20266518`, run M-310, then run the frozen analyzer. Do not edit its code or use M-367/M-368 roots for tuning. Collection has not started, so the registered seed block remains available.

At the last time check (2026-11-08 08:13 UTC / 02:13 America/Chicago), the effort cap recorded in the preregistration/checkpoint was about 03:37 America/Chicago (09:37 UTC). A fresh continuation should verify the active effort window before starting work; do not imply work continued after this checkpoint.

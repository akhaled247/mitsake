---
title: EX-221 expanded exact empty-bag endgame preregistration
agent_load: optional
---

# EX-221 — expanded exact empty-bag endgame vs `macondo-simming`

**Preregistered:** 2026-10-27, before implementation and panels.

## Hypothesis

When the bag is empty, the unseen multiset is the opponent's exact rack, so endgame solving has no hidden-rack uncertainty. Mitsake currently routes to exact minimax only when both known racks contain at most six total tiles. Macondo routes to its endgame solver in a broader late-game region (the M-218 source survey records exact-endgame handoff at unseen ≤7). Extending our exact solver to positions with at most ten total rack tiles should reduce endgame spread loss without changing the midgame rollout policy.

Macondo's published source/release notes describe an actively developed endgame solver and pre-endgame routing ([Macondo v0.13.8 release](https://github.com/domino14/macondo/releases/tag/v0.13.8)). MAGPIE documents a similar phase split between exact endgame and pre-endgame solving ([MAGPIE README](https://github.com/jvc56/MAGPIE/blob/main/README.md#solving-a-pre-endgame)). Both are mechanism references only; no GPL code is copied.

## Single intervention

Add a default-off court setting `search_exact_endgame_tile_threshold=10`, increasing the exact empty-bag rack-size ceiling from the existing 6. The exact solver and all game rules remain unchanged. The solver still activates only when the bag is empty and the opponent rack is fully known from `unseen`.

## Court

EX-182 kwargs plus the expanded exact-endgame threshold:

- Opponent: `macondo-simming`
- `search_rollout_depth=2`
- `search_rollout_depth_ms_cap=1200`
- `search_candidates=12`
- `search_trials=8`
- `search_candidate_pool=equity_score_union`
- `search_reply_eval=max_score`
- `search_rollout_utility=legacy`
- `search_exact_endgame_tile_threshold=10`
- `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`

## Seeds and artifacts

- Fresh block: `20263881`–`20263900`, registered in `docs/plan/benchmark-seeds.md`.
- SC-RUN: 5 games (`20263881`–`20263885`), crushed-regression screen only.
- Confirm: 20 games (`20263881`–`20263900`) if the SC-RUN is not crushed. This is a preregistered widen because empty-bag endgame positions occur in only part of a game and 10-game run noise is large.
- Same-seed timelines: all 20 confirm games; matching court flags.
- JSON: `bench-external/EX-221_scrun_20263881_5games.json` and `bench-external/EX-221_confirm_20263881_20games.json`.

## Gates

The SC-RUN may stop the experiment only if mean spread ≤ −40 or score_rate ≤ 0.15. Classify the 20-game confirm using the S4 thresholds: `significant_win` requires mean spread ≥ +8 and 95% CI lower bound > 0; `significant_loss` requires mean ≤ −8 and CI upper bound < 0; otherwise ambiguous. No rung promotion on the screen. Rung 13 clears only on `significant_win` in the confirm.

## Required diagnostics

Record mean spread and 95% CI, score rate, W-D-L, cap-hit fraction, exact-solve count/nodes/time, wall time, git revision, exact commands, and 3–5 loss patterns from JSONL. In same-seed timelines, report how often the expanded exact route activates and whether late-game spread improves relative to the archived EX-182 baseline.

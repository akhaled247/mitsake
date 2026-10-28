---
title: EX-220 paired complete rollout worlds preregistration
agent_load: optional
---

# EX-220 — paired complete rollout worlds vs `macondo-simming`

**Preregistered:** 2026-10-27, before implementation and panels.

## Hypothesis

When `pair_trial_samples` is enabled, EX-182 currently shares only the sampled opponent rack across candidate moves. Each candidate independently reshuffles the residual bag before refill draws. The candidates therefore see different stochastic refill sequences, adding avoidable noise to a choice that should compare moves under the same sampled world.

The treatment will pair both the opponent rack and the residual bag order. Each candidate in a trial will use the same hidden rack and the same without-replacement refill sequence. This common-random-world treatment should improve root move selection at unchanged rollout depth, candidate count, trial count, and wall cap.

Mechanism reference: M-218 identifies paired-world best-arm racing in the MIT-licensed `scrabble` crate as a useful mechanism. This change independently implements the shared-world idea; no upstream code is copied. See [published crate source](https://docs.rs/scrabble/0.1.0/src/scrabble/sim.rs.html) and the source survey in `M-218_external_mechanism_survey.md`.

## Single intervention

Strengthen the existing default-off `search_pair_trial_samples` treatment so each paired trial shares a complete hidden world: sampled opponent rack plus one shuffled residual-bag order consumed consistently by every candidate. Ordinary independent trials and default champion behavior remain unchanged.

## Court

EX-182 court plus `--search-pair-trial-samples`:

- Opponent: `macondo-simming`
- `search_rollout_depth=2`
- `search_rollout_depth_ms_cap=1200`
- `search_candidates=12`
- `search_trials=8`
- `search_candidate_pool=equity_score_union`
- `search_reply_eval=max_score`
- `search_rollout_utility=legacy`
- `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`

## Seeds and artifacts

- Fresh block: `20263871`–`20263880`, registered in `docs/plan/benchmark-seeds.md`.
- SC-RUN: 5 games (`20263871`–`20263875`), crushed-regression screen only.
- Confirm: 10 games (`20263871`–`20263880`), required for classification regardless of SC-RUN strength result.
- Same-seed confirm timelines: all 10 seeds, matching court flags.
- JSON: `bench-external/EX-220_scrun_20263871_5games.json` and `bench-external/EX-220_confirm_20263871_10games.json`.

## Gates

Classify only the 10-game confirm using S4 thresholds: `significant_win` requires mean spread ≥ +8 and 95% CI lower bound > 0; `significant_loss` requires mean ≤ −8 and CI upper bound < 0; otherwise ambiguous. A 5-game screen may stop only if mean ≤ −40 or score_rate ≤ 0.15. No promotion on a positive mean or 5-game screen. A win clears rung 13 only if the preregistered confirm meets the significant-win rule.

## Required diagnostics

Record mean spread and 95% CI, score rate, W-D-L, cap-hit fraction, full/fallback trial counts, wall time, git revision, exact command, and 3–5 loss patterns from JSONL. Replay EX-182 baseline timelines already archived at `traces/EX-182-baseline-timeline.jsonl`; compare EX-220 timelines for candidate/rack variability and cap behavior.

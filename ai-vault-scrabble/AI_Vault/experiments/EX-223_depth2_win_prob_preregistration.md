---
title: EX-223 depth-2 win-probability objective preregistration
agent_load: optional
---

# EX-223 — depth-2 trials ranked by win probability vs `macondo-simming`

**Preregistered:** 2026-10-28, before implementation and before any panel on these seeds.

## Hypothesis

`SIMMING_BOT` chooses `WinningPlay` by mean win probability, then equity only when win probabilities are indistinguishable (`montecarlo.go` `sortPlaysByWinRate`). Each iteration looks up a win probability from the absolute spread plus leftover and the unseen-tile count. Mitsake depth-2 ranks candidates by the mean of the legacy trial value (point delta plus our leave). That is a different objective: a volatile line and a safe line with the same mean spread are tied for us, and they are not tied for simming once the current score is far from zero.

EX-198 added a linear `search_match_margin_weight * spread` onto every trial. That knob was falsified. EX-223 does not repeat it. Each trial is passed through a fixed normal cdf of the absolute margin, and candidates are ordered by mean win probability.

Macondo is GPL-3.0. This package copies no source and no `winpct.csv` table. The normal model below is mitsake's, with constants frozen here.

## Single intervention

Opt-in `search_depth2_objective=win_prob` on the frozen EX-182 court (uniform racks, `max_score` reply, legacy trial value, threshold 6, score-sacrifice guard left on). No posterior, no inner-eval change, no extra plies. The guard still rejects a chosen play whose score is below the top equity candidate, so this package cannot select a lower-scoring consolidation.

For each trial, including depth-1 cap fallbacks:

- `margin = (our_score - opp_score) + trial_value`
- `tiles_unseen = bag_count + opponent_rack_size` at the decision
- If `tiles_unseen == 0`: win probability is 1, 0.5, or 0 when `margin` is positive, zero, or negative
- Otherwise `sigma = max(12, 18 + 8 * sqrt(tiles_unseen))`, `adjusted = margin - 8` (opponent is to move after an even ply count; tempo is 8 points), and win probability is the standard normal cdf of `adjusted / sigma`

Selection: higher mean win probability wins. If both means are above 0.995 or both are below 0.005, or they differ by at most 1e-9, break the tie by higher mean legacy trial value. Constants are not to be refit after the panel.

## Court

- Opponent: `macondo-simming`
- `search_rollout_depth=2`
- `search_rollout_depth_ms_cap=1200`
- `search_candidates=12`
- `search_trials=8`
- `search_candidate_pool=equity_score_union`
- `search_reply_eval=max_score`
- `search_rollout_utility=legacy`
- `search_exact_endgame_tile_threshold=6`
- `search_depth2_objective=win_prob`
- `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`
- `SCRABBLE_ENGINE=rust`

## Seeds, panels, and artifacts

Registered in `docs/plan/benchmark-seeds.md` before implementation:

- First screen block `20263936`–`20263940` was aborted with no JSON: game 1 finished at spread +65, then the Macondo helper hit its 1200s timeout on game 2 while a full pytest shared the CPU. That block is consumed and is not a strength result. The single finished game is not a screen.
- Replacement screen, registered before the rerun: 5 games `20263961`–`20263965`
- If not crushed, 20-game confirm `20263961`–`20263980`
- Guardrail 5 games vs `macondo-hasty-cgp` on `20263956`–`20263960` (diagnostic only)
- JSON: `bench-external/EX-223_scrun_20263961_5games.json`, and `EX-223_confirm_20263961_20games.json` if the screen is not crushed
- Same-seed timelines for the games that are actually run

Hypothesis, constants, court, and gates are unchanged.

## Gates

SC-RUN stops the confirm only if mean spread ≤ −40 or score rate ≤ 0.15. The 20-game confirm uses S4: significant win is mean ≥ +8 and 95% CI lower > 0; significant loss is mean ≤ −8 and CI upper < 0; otherwise ambiguous. No promotion on the screen. Rung 13 clears only on a significant-win confirm.

## Required diagnostics

Mean spread and 95% CI, score rate, W-D-L, cap-hit fraction, exact-solve nodes and time, wall time, git revision, the exact command, and 3–5 loss patterns from the timeline JSONL.

# EX-121 — NWL23 dual candidate pool vs `macondo-hasty-cgp`

**Preregistered:** 2026-10-18 (session 68)

## Hypothesis

Rollout only sees equity-ranked roots; high-score / low-equity defensive lines never enter the candidate set (search bias in MDP terms: the action space is misspecified). Union of top-6 by equity and top-6 by score widens the root set without changing reply model or trials.

**Cross-discipline:** action-space restriction in approximate dynamic programming; analogous to missing actions in options frameworks.

## Panel

| Field | Value |
| --- | --- |
| Opponent | `macondo-hasty-cgp` |
| Seeds | `20262721`–`20262730` (10 games) |
| Knob | `search_candidate_pool=equity_score_union` |
| Control (implicit) | champion `equity` pool + EX-114 NWL23 equity (no TW exposure when klv2) |
| Other kwargs | depth-1, 6×4, `max_score` reply, `legacy` rollout |

## Gate

`significant_win` on `classify_prefix_panel` (mean ≥ +8, CI lower > 0) → formal rung 1 **CLEARED**.

## Runtime

Prefix only; no main unless gate passes.

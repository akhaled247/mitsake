# EX-143 — NWL23 rung 12: `equity_score_union` main (20g)

**Preregistered:** 2026-10-18 (session 70)

## Context

EX-142 equity-only main (20g): **+6.9**, ambiguous. EX-140 **dual pool** prefix: **+41.4**, ambiguous (CI lower −5.1). Depth-2 @ 1200 ms **withdrawn before run**: `equity_lead_floor` requires `rollout_depth=1` and with floor `1e9` rollout overrides never apply — search is **static equity over the candidate pool** (see `agents._keep_rollout_override`).

## Hypothesis (game theory / action set)

Vs stochastic level-5, parity on pure top-6 equity suggests **binding constraint is candidate coverage**, not MC variance. Union of top equity and top score moves enlarges the feasible set for static equity pick (cf. expanding pure-strategy support in mixed games).

## Single knob

- `search_candidate_pool`: **equity → equity_score_union**

## Held constant

- `search_equity_lead_floor=1e9`, 6×4, depth-1, `max_score` reply, `legacy` utility, rust, NWL23

## Opponent

`macondo-level5-prob`

## Seeds

`20262961` … `20262980` (20 games, main sample).

## Runtime gate

4-game SC-RUN on `20262961`–`20262964`; conservative 40g estimate ≤ 1200 s.

## Gates

S4 `classify_prefix_panel` on the 20-game report (main gate: mean ≥ 8, CI lower > 0).

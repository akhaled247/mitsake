# M-155 — Belief-aware rollout design (rust contract)

**Phase:** `S-TIER-B-SEARCH`  
**References:** M-122, M-150 v2 traces, EX-185 mechanism, M-99 spec

## Problem

Depth-2 trials use **max-score** opponent reply (`generate_plays_best`) and **legacy** utility `score − reply + leave`. Simming uses stochastic replies and nested search; EX-185 showed Python **`level5_mix`** improves mechanism realism but **100%** depth-2 cap-hit and **Python-only** path.

## In scope (M-158 / EX-198)

| Item | Contract |
| --- | --- |
| **Match-margin bias** | Add `search_match_margin_weight` × **current spread (us − opp)** to each depth-2 trial value in rust and Python. Spread from `PublicView.scores` at decision time. Aligns rollouts with **match outcome** without full infer belief. |
| **PyO3** | `search_choose_depth2(..., match_margin_weight: Option<f64>)` |
| **Eligibility** | `_rust_rollout_eligible()` true when weight is set (non-zero) and other EX-182 kwargs unchanged |
| **Mechanism traces** | M-163 records `match_margin_weight` + spread on instrumented rows |

## Out of scope (this phase)

| Item | Rationale |
| --- | --- |
| Full rust **`level5_mix`** / equity top-3 reply | M-122 **NO-GO** — cost + cap-hit (EX-185) |
| Explicit rack **belief** particle filter | Needs new state + parity surface; defer to follow-up LOOP |
| `macondo_reply` in v2 harvest | M-149 v2a — still `null` in M-150 |
| Champion default / ms-cap ladder widen | Forbidden without owner decision |

## EX-198 court package (indicative)

Frozen EX-182 + single knob **`search_match_margin_weight`** (prereg names numeric value after M-158 smoke).

## Parity

Python `_depth2_trial_value` / `_rollout_trial_value` apply the same bias term when weight set; rust `depth2_trial_value` + `legacy_trial_value` mirror.

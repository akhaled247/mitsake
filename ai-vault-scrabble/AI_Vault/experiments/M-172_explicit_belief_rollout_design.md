# M-172 — Explicit belief rollout design

**Phase:** `S-TIER-B-POMDP-CORE`  
**References:** [`M-98_endgame_negamax_parity_note.md`](M-98_endgame_negamax_parity_note.md), [`M-150_trace_v2_harvest_results.md`](M-150_trace_v2_harvest_results.md), [`M-157_rust_stochastic_reply_go_no_go.md`](M-157_rust_stochastic_reply_go_no_go.md), [`M-155_belief_aware_rollout_design.md`](M-155_belief_aware_rollout_design.md)

## Problem

Depth-2 trials draw opponent racks **uniformly** from the unseen bag (`sample_opponent_from_pool`). Macondo **simming-infer** maintains a belief over opponent leaves; our CGP harness does not expose infer state into rust rollouts.

## In scope (EX-200 / M-174)

| Item | Contract |
| --- | --- |
| **Leave-weighted rack sample** | Knob `search_leave_weighted_rack_sample` (float **> 0**). Each opponent tile draw in a trial uses softmax weights from **Macondo klv2** leave increment on the partial rack (requires `init_nwl23_klv2`). |
| **PyO3** | `search_choose_depth2(..., leave_weighted_rack_sample: f64)` |
| **Python mirror** | `_sample_opponent_for_trial` in `agents.py` when knob set |
| **Eligibility** | Rust path only when klv2 loaded and weight **> 0**; else fall back to uniform with trace flag |
| **Mechanism** | M-163-style field `leave_weighted_rack_sample` on timeline when instrumented |

## Out of scope

| Item | Rationale |
| --- | --- |
| Full **infer** particle filter / exchange inference | Needs Macondo subprocess state — M-98 |
| Rust **`level5_mix`** reply | M-157 **NO-GO** (unchanged) |
| Champion default / ms-cap widen | Forbidden |

## EX-200 court (indicative)

Frozen **EX-182** + **`search_leave_weighted_rack_sample=0.25`** (single knob). Margin weight from EX-198 **off** unless prereg documents combo (this phase: **one knob**).

## Parity

Fixed-seed fixtures: python vs rust depth-2 move choice with weight **0** matches baseline; with weight **> 0** and klv2 loaded, moves may differ stochastically — parity tests use **same seed** and assert identical choice.

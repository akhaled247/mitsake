# M-154 — Tier B search phase charter

**Phase:** `S-TIER-B-SEARCH` (M-154–M-169)  
**Initiative:** `NWL23-MACONDO-ELITE`  
**Spec:** [`SPEC-mitsake-ladder-supremacy.md`](../../../docs/spec/SPEC-mitsake-ladder-supremacy.md) Tier B (search)  
**Capability map:** [`CAPABILITY-MAP-mitsake-ladder-supremacy.md`](../../../docs/spec/CAPABILITY-MAP-mitsake-ladder-supremacy.md)  
**Prior exit:** [`M-153_tier_a_minor_synthesis.md`](M-153_tier_a_minor_synthesis.md)

## Frozen baseline

**EX-182** rust court: depth-2 @ **1200** ms, k=**12**, trials=**8**, `equity_score_union`, `max_score` / `legacy`, `depth2_equity_gap_max=null` unless an `EX-###` declares one knob.

## Serial strength panels

| Order | EX | Seeds (SC-RUN 5g) | Knob class |
| --- | --- | --- | --- |
| 1 | **EX-198** | `20263591`–`20263595` | Match-margin rollout bias (belief / outcome alignment) |
| 2 | **EX-199** | `20263601`–`20263605` | Equity-gap trial rebalancing (clock-smart effort) |
| Guard | **M-168** | `20263611`–`20263615` | Hasty-cgp regression only |

No prereg JSON before vault prereg md. No champion default change.

## Halt lines

- **M-157 no-go** on reply port → EX-198 uses utility/effort package only (document in prereg).
- **EX-198** mean ≤ **−40** → no 10g confirm; **EX-199** may still run on EX-182 baseline per `OQ-TB3` in `tasks/plan.md`.
- Rung 13 remains **BLOCKED** unless owner opens ladder confirm with **`significant_win`**.

## Engineering scope

- Rust-unified depth-2 only for promotion-class paths (`_rust_rollout_eligible()`).
- Full rust `level5_mix` clone remains **out of scope** unless owner overrides M-122 (see M-157).

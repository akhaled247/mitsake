# M-157 — Go/no-go: narrow rust stochastic reply

**Decision:** **NO-GO** for M-158 reply-port implementation (2026-10-24)

## Label

**NO-GO** — do **not** implement rust `level5_mix` / full-play equity top-3 reply in **S-TIER-B-SEARCH**. Proceed with **match-margin rollout bias** (M-155) for **EX-198** and **trial rebalance** (M-160) for **EX-199**.

## Revisit vs M-122

| Criterion | M-122 | M-157 narrow port |
| --- | --- | --- |
| Full `generate_plays` + equity top-3 per trial reply | Required for parity | Still **per-trial** cost under 1200 ms cap |
| M-150 v2 calibration | N/A | `macondo_reply` still **null** — no held-out weight fit |
| EX-185 lesson | 100% cap-hit Python path | Rust port risks **same** cap pathology |

## EX-198 fallback (approved)

**Single knob:** `search_match_margin_weight` (rust-eligible). Documented in `M-155_belief_aware_rollout_design.md`.

## Effort estimate if owner overrides later

~2 sessions (M-122 table unchanged); requires new `EX-###` and owner OK on M-122 override.

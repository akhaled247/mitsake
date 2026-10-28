---
title: EX-211 SC-RUN results
agent_load: optional
---

# EX-211 — SC-RUN 5g results (depth-4 rollout, trials=4)

**Artifact:** bench-external/EX-211_scrun_20263771_5games.json
**Date:** 2026-10-27 session 111. **Rev:** 5d166e3 (+ working tree)
**Court:** depth-4 rust rollout, trials=4, k=12, union pool, cap 1200 ms (all other knobs default)

## Mean spread (95% CI)

**−5.0** (**−101.1** to **+91.1**), 2–0–3 W-D-L — not crushed → **10g confirm launched** (`bench-external/EX-211_confirm_20263771_10games.json`). Per M-222 the 5g number carries no strength signal.

## Diagnostics (from JSON) — the real discovery

- **mean 474 ms/decision, cap-hit 0.00** — depth-4 @ trials=4 runs at **half** the depth-2 court's wall with zero cap pressure.
- Headroom ⇒ **EX-212 preregistered**: depth-4 @ trials=8 ≈ 950 ms = exact wall parity with the frozen depth-2 court (registered `20263781+` before reading the EX-211 confirm, per no-post-hoc discipline).
- trials full/fallback counters show 0 (depth-4 trials recorded under the depth-2 diagnostic fields at this rev — known recording gap; the 474 ms/decision and 0 cap-hits are the operative numbers).

## Engineering ledger

- `search_rollout_depth=4` now rust-native (ply-loop trial function; depth-2 behavior bit-identical — parity suites green, full gate **408 passed, 1 skipped**).
- M-224 microbench (`scripts/profile_movegen_primitives.py`): full movegen 1.19 ms, cross-masks 0.135 ms — gen cost was never the bottleneck; per-trial overhead ≈ 7.4 ms at depth-2.

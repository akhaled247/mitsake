---
title: EX-209 preregistration
agent_load: optional
---

# EX-209 — depth-2 sequential halving effort allocation vs `macondo-simming`

**Preregistered:** 2026-10-26 (session 110; next mechanism after EX-206 crushed / EX-207 ambiguous)

## Hypothesis

The court is **clock-bound**: EX-207 10g diagnostics show cap-hit **34.2%** of decisions (41/120 degrade to depth-1 mid-loop) at mean 1036 ms vs cap 1200, with uniform `k=12 × trials=8` allocation. Uniform allocation spends 8 trials on clearly-dominated candidates and too few on close calls. **Sequential halving** (MIT crate `scrabble` `sim.rs` pattern) allocates the same total trial budget in elimination rounds: every round evaluates all survivors with a fixed per-round trial count using pair-sampled racks, halves the field by current mean, and stops on a wall-clock guard. With k=12, trials=8, per-round 4: totals stay ≈ 96 (12×4 + 6×4 + 3×4 + 2×4 + 1×4), but the winner earns ~20 effective trials vs 8 — sharper decisions within the same 1200 ms cap.

**Primary intervention (single):** `search_depth2_sequential_halving=true` on the EX-182 frozen court (inner eval stays default `score`; no other knob changes).

**Predicted diagnostic movement:** depth2_cap_hit_fraction ↓ (fewer decisions degrade mid-loop); depth2_trials_full concentrated on leaders; mean spread holds or rises vs EX-182 baseline (+15.3 ambiguous).

## Court

EX-182 frozen kwargs (rust depth-2 @ 1200 ms, k=12, trials=8, `equity_score_union`, legacy utility, `search_reply_eval=max_score`) + `search_depth2_sequential_halving`. Opponent `macondo-simming`; `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`.

## Seeds

SC-RUN 5g: `20263751`–`20263755` (registered). Confirm 10g `20263751`–`20263760` if SC-RUN mean **> −40**.

## Gates

- **crushed:** mean ≤ −40 or score_rate ≤ 0.15 on SC-RUN → no confirm, next mechanism (belief-aware sampling per M-218).
- **significant_win (confirm 10g):** mean ≥ +8 AND 95% CI lower > 0 → rung 13 clear path + registry confirm.
- **ambiguous:** do not advance; widen on new seeds or iterate.
- Incompatibilities enforced: `pair_trial_samples`, `depth2_trial_rebalance_top_k` (validation error); requires rust depth-2 court.

## Commands

```text
cd mitsake
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
.\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id EX-209-SCRUN --base-seed 20263751 --games 5 --macondo-opponent macondo-simming --search-rollout-depth 2 --search-rollout-depth-ms-cap 1200 --search-candidates 12 --search-trials 8 --search-candidate-pool equity_score_union --search-depth2-sequential-halving --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-209_scrun_20263751_5games.json --overwrite
```

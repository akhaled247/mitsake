---
title: EX-214 preregistration
agent_load: optional
---

# EX-214 — Stop99-lite wide-root adaptive early-stopping court vs `macondo-simming`

**Preregistered:** 2026-10-27 (session 112; last untested high-leverage allocation design in the ledger)

## Hypothesis

Macondo's actual root allocation keeps **up to ~100 root candidates** with adaptive early stopping (check every batch; stop when the leader's lower confidence bound beats the runner-up's upper bound; ceiling). Our courts keep k=12 fixed and either run uniform trials or narrow to a single survivor (SH, ambiguous). **EX-214 tests wide roots + adaptive stopping:** k=100 (union pool), batched pair-sampled trials, UCB/LCB stop between batches with a total-trial ceiling that holds the 1200 ms wall.

**Why this might move the band:** the depth-2 family band (+15) may partly reflect root truncation — the union pool's top-12 by equity/score may exclude the sim-optimal root that Macondo's 100-root search evaluates. Wide roots + cheap first batches + adaptive stopping is the only way to test that within the clock (first batch: 100 × 1 trial ≈ 740 ms; survivors get more).

**Primary intervention (single mechanism):** `search_depth2_stop99` rust-native allocation mode (wide root pool + batched trials + confidence stop), k=100, cap 1200 ms, depth-2, all other knobs default.

## Court

EX-182 kwargs with `search_candidates=100` + the Stop99 allocation knob (to be implemented; rust-native; pair-sampled batches; stop when leader LCB > runner-up UCB at 95%, ceiling ~160 total trials, hard wall stop).

## Seeds

SC-RUN 5g: `20263801`–`20263805` (registered). Confirm 10g `20263801`–`20263810` if SC-RUN mean **> −40**.

## Gates

S4 defaults; M-222 policy applies (5g gates crushed-regression only). Also: compare depth-2 diagnostics (ms/decision must stay ≤ ~1100; trials_full concentration) and, if ambiguous, this is the last allocation EX before the loop pivots to rollout-model repair (residual rack re-sampling per ply) or the 20–40g registry panel.

## Implementation notes (session 112)

- Rust: new branch in `search_choose_depth2` — build trial batches of pair-sampled racks (batch size b=1..2), evaluate all live candidates per batch, track mean + M2 per candidate, stop when `leader_mean − z·se_leader > runner_mean + z·se_runner` (z=1.96) or ceiling/wall. Root pool: extend `rank_search_candidates` cap to 100 via existing `candidates` param (k already parametric).
- Forensics first: `traces/EX-211-depth4-timeline.jsonl` (running) to close the depth-4 post-mortem before implementing.

# M-118 — Midgame vs opening cap-hit profile (EX-182 court)

**Session:** S-RUNG13-RUST-COURT / M-118 (2026-10-23)  
**Git:** `4818b79` (dirty tree)  
**Frozen court:** rust, depth-2, ms cap **1200**, k=**12**, trials=**8**, `equity_score_union`, `max_score` reply, `legacy` utility.

## Commands (evidence)

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
.\.venv\Scripts\python.exe scripts/profile_midgame_cap_hit_m118.py --overwrite
# → AI_Vault/experiments/M-118_profile_midgame_cap_hit.json
```

**M-110 baseline (unchanged, cited for opening-only aggregate):**

```text
.\.venv\Scripts\python.exe scripts/profile_union_court_cap_hits.py
# → M-110_profile_union_cap_hits_stdout.json (self_play depth2_cap_hit_fraction 0.7083 / 24)
.\.venv\Scripts\python.exe scripts/profile_search_three_positions.py ^
  --rollout-depth 2 --rollout-depth-ms-cap 1200 --candidates 12 --trials 8 ^
  --search-candidate-pool equity_score_union ^
  --json-out AI_Vault/experiments/M-110_profile_three_positions_ex182.json --overwrite
```

## Protocol

1. **Fixed trace:** Record `PublicView` at each of **24** decisions while two EX-182 agents self-play `sample_opening.json` (`base_seed=20263241`), same method as `sweep_rollout_ms_cap.py`.
2. **Segment labels:** **Opening** = decision indices **0–7**; **midgame** = indices **8–23** (bag **86→0**, placed tiles **0→92**).
3. **Measurement:** Re-run `choose` on each frozen view at **1200 ms** cap (not live self-play), so cap-hit fractions are comparable across segments.
4. **Midgame fixture:** One-shot profile at game state after **12** plies of the same replay (`midgame_after_12_plies_ex182`, bag **39**, **47** tiles placed).

## Results (2026-10-23 run)

| Segment | Decisions | Cap-hit fraction | Mean `rollout_elapsed_ms` / decision | Rust path |
| --- | ---: | ---: | ---: | --- |
| Opening (idx 0–7) | 8 | **0.50** (4/8) | **1242.3** | 8/8 |
| Midgame (idx 8–23) | 16 | **0.6875** (11/16) | **1297.0** | 16/16 |
| All trace (idx 0–23) | 24 | **0.625** (15/24) | **1278.7** | 24/24 |

**M-110 self-play aggregate (live, same seed, undifferentiated):** **0.7083** (17/24) — higher than trace-rerun **0.625** because live play applies chosen moves under cap pressure; trace-rerun isolates positions and is the fair opening vs midgame comparator.

### One-shot fixtures (opening vs midgame board)

| Fixture | Cap hit? | `rollout_elapsed_ms` | `root_gen_seconds` / `wall_seconds` | Notes |
| --- | --- | ---: | --- | --- |
| `opening_seed7` (M-110) | yes | 2799.8 | 1.74 / 3.17 (~55% gen) | Sparse board; rollout binding |
| `after_one_greedy_opening` (M-110) | yes | 1337.1 | 1.31 / 1.34 (~98% gen) | Early crowded; gen-heavy one-shot |
| `midgame_after_12_plies_ex182` (M-118) | **no** | 1070.2 | 1.05 / 1.07 (~98% gen) | Under cap; still **rust** depth-2 |

**Midgame trace decisions with bag still full (idx 8–15, bag ≥ 23):** **8/8** cap-hit (**1.0**), mean rollout **~1688 ms** — tighter than opening segment on comparable bag counts.

## Rust path share

**100%** rust-eligible (`search_path=rust`) on all 24 trace reruns and the midgame fixture — consistent with EX-182 lead court audit in M-110.

## Throughput target recommendation

| Question | Answer |
| --- | --- |
| Opening vs midgame for **depth-2 / cap-hit** work? | **Prefer midgame** in self-play: cap-hit rate **+19 pp** vs opening segment (0.6875 vs 0.50) and **+4.5%** higher mean rollout ms on the trace. Dense midgame plies (indices 8–15) are **all** cap-hit. |
| Opening still in scope? | **Yes.** Opening segment still hits cap on **half** of decisions; `opening_seed7` one-shot still cap-hits. EX-182 panel decisions are not “opening only.” |
| Root gen vs rollout in midgame? | **Split picture:** crowded **one-shot** midgame fixture is **gen-dominated** (D-003-style) on wall clock, but **trace midgame** decisions remain **rollout/cap-hit bound** — same tension as M-111. Do **not** pivot to GADDAG from this memo alone. |
| **EX-193** (optional midgame throughput)? | **Defer** unless a later slice needs a dedicated midgame knob; **M-120–M-121** equity-gap gate addresses court-wide rollout efficiency first. Revisit EX-193 only if gap gate passes SC-RUN but cap-hit stays **>60%** on indices 8–15. |

**Single line for M-120+:** Keep **general** rust depth-2 efficiency (equity-gap gate, trial scheduling); weight validation toward **midgame trace indices 8–15**, not opening-only fixtures.

## Artifacts

| File | Role |
| --- | --- |
| `M-118_profile_midgame_cap_hit.json` | Segments + per-decision table + midgame fixture |
| `scripts/profile_midgame_cap_hit_m118.py` | Repro script |
| `M-110_profile_union_cap_hits_stdout.json` | Opening-aggregate baseline |
| `M-110_profile_three_positions_ex182.json` | Opening / early crowded one-shots |

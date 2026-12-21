# M-1011 — depth-2 spread_min_top4 (local seedless screen)

**Status:** CLOSED **INTEGRITY FAIL / NO INFERENCE** (2026-12-13). Closeout `M-1011_depth2_spread_min_top4_closeout.md`; profile `M-1011_profile.json` preserved (**descriptive only**; invalid integrity pass). Mechanism reverted; runner/tests retained.

## Duplicate screen (pre-registration)

| Candidate | Vault / code hit | Verdict |
| --- | --- | --- |
| EX-231 / M-1010 `bingo_quiescence_extension` | `EX-231_bingo_quiescence_results.md` | **closed** — M-1010 stopped as duplicate |
| EX-199 / M-1009 trial rebalance top-4 | EX-199, M-1009 closeout | **closed** |
| M-1005 partial CRN / `pair_trial_samples` | M-1005 closeout | **retained opt-in** — different mechanism |
| M-1006 `score_exch`, M-1007 `threat_min_top4` (reverted) | M-1006/1007 closeouts | **closed** — equity-min overlay, not spread+leave |
| EX-224 / `counter_search` (top-3, counter−reply score) | Macondo EX-224, `counter_search_reply` | **closed family** — not spread with leaves |
| EX-215/216 reply top-K stochastic overlays | benchmark seeds / results | **closed** |
| EX-237 RAVE, leave_weighted EX-200/203 | gap matrix | **closed / exhausted marginal** |
| `spread_min_top4` string | repo `rg` before implementation | **no prior** |

## Motivation

M-995 costly Macondo losses (−500+ spreads) motivate a **pessimistic opponent-reply model** on high-leverage rollouts without re-opening quiescence, CRN, or equity-only overlays. **Hypothesis:** on the serial **12×64** spread court, selecting the top-4 score reply that **minimizes legacy spread after our max-score counter** (including rack leaves) improves held-out depth-2 spread regret vs `score`/`max_score` reply at acceptable wall cost.

## Mechanism

| Arm | `depth2_inner_eval` |
| --- | --- |
| Control | `score` |
| Treatment | `spread_min_top4` |

On opponent reply ply only: enumerate top-4 **score** replies; for each, evaluate  
`root_score − reply_score + best_counter_score + own_leave − opponent_leave_after_reply`  
with **no bag refill** between reply and counter; pick the minimizing reply. Opt-in only (`spread_min_top4_reply` in `search.rs`).

**Shared court:** serial `rollout_depth=2`, `candidates=12`, `trials=64`, `rollout_depth_ms_cap=3_600_000`, `equity_score_union`, `reply_eval=max_score`, `depth2_objective=spread`, `depth2_transition=legacy`, `pair_trial_samples=false`, `search_native_partial_opponent_rack=false`, one worker, `SCRABBLE_ENGINE=rust`.

## Local court

**Fixtures (12):** 101110007 … 101110117 (step 10). Greedy plies: **4**; bag ≥ **7** at decision. Search seed: `fixture_seed ^ 0x1011A000`. Held-out regret: 32 racks via `diagnostic_shared_trial_racks` with `fixture_seed ^ 0x1011B000`.

**Forbidden cohorts:** 100110xxx–101010xxx, 100710xxx, 9981xxxx, official Macondo blocks.

## Prospective gates

**Correctness:** M-1011 focused pytest; repeatable actions; `simulations==768`, no fallback, no cap; control `spread_min_top4` activations **0**; treatment activations **>0** on ≥6/12.

**Effect:** action change ≥3/12; mean held-out spread regret reduction ≥0.25.

**Cost:** root wall geomean ratio ≤1.35; worst ≤2.0; CPU geomean descriptive.

**Disposition:** fail → NO ADVANCE, scoped revert of M-1011 Rust/agents hunks; pass → retain opt-in pending external evaluation; no champion default.

## Commands

```text
cd mitsake
.\.venv\Scripts\maturin develop --release
.\.venv\Scripts\python.exe -m pytest tests/test_m1011_depth2_spread_min_top4_screen.py -q
.\.venv\Scripts\python.exe scripts/m1011_depth2_spread_min_top4_local_screen.py --validate-only
.\.venv\Scripts\python.exe scripts/m1011_depth2_spread_min_top4_local_screen.py --execute --overwrite
```
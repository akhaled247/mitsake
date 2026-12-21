# M-1019 — depth-2 `empirical_win_prob` vs `spread` root objective (local seedless screen)

**Status:** **CLOSED / DUPLICATE / INTEGRITY STOP / NO INFERENCE** — same existing `depth2_objective=empirical_win_prob` as **EX-275** (12×64 confirm ambiguous, no promotion) and **EX-276** (bingo-stratified empirical objective). Execute interrupted before any valid `M-1019_profile.json`; fixtures **101910007–101910117** retired. Runner/tests retained as provenance only. See `M-1019_duplicate_integrity_stop_closeout.md`. Do not retune `empirical_win_prob` without a materially new preregistered mechanism.

## Motivation (source-backed)

Pinned Macondo v0.13.9 Monte Carlo ranks active root candidates by **empirical win/draw rate** from completed simulation worlds, with static equity as a near-terminal tie-break (`montecarlo/montecarlo.go`, `stopping_condition.go` / `AutoStopper` family; M-623/M-777 audit). Mitsake default depth-2 **spread** objective ranks roots by mean trial spread return on the same rollouts.

**Hypothesis:** On a fresh serial **12×64** spread court, selecting roots by existing opt-in `depth2_objective=empirical_win_prob` (W/D/L sign of trial outcomes, existing tie-break) improves **held-out depth-2 spread regret** on enough midbag positions to justify external testing, without unacceptable root wall vs `spread`.

## Duplicate audit

| Family | Verdict |
| --- | --- |
| M-1018 `static_equity_reply`, M-1013 full `static_equity`, M-1003 `equity_select` | closed static-equity inner routes |
| M-1007/M-1011/M-1012 top-4 reply rules | closed |
| M-1006 `score_exch`, M-1009/EX-199 trial rebalance, EX-224 `counter_search*` | excluded / closed |
| M-1016 `parallel_inner_movegen` | retained opt-in; not this route |
| M-1001 `imm_backup`, `win_prob` / `margin_cvar25` / `cvar25` | distinct objectives |
| M-623/M-777 Macondo `empirical_win_prob` panels | **12×8 / parallel packages**; not this **12×64** local proxy court |
| EX-215/216 `reply_topk` overlays | closed Macondo reply-distribution family |
| Retune **1018xxxx**, **101710xxx**, Macondo **20301435–20301474** | forbidden |

## Mechanism (single opt-in)

| Arm | `depth2_objective` |
| --- | --- |
| Control | `spread` |
| Treatment | `empirical_win_prob` |

**No new formulas or Rust/Python selector edits.** Use the production `empirical_win_prob` implementation unchanged (`search.rs` W/D/L aggregation; existing tie-break).

**Shared court:** serial `rollout_depth=2`, `candidates=12`, `trials=64`, `rollout_depth_ms_cap=3_600_000`, `candidate_pool=equity_score_union`, `depth2_inner_eval=score`, `reply_eval=max_score`, `depth2_transition=legacy`, `search_depth2_allocator=uniform`, `pair_trial_samples=false`, one worker, `SCRABBLE_ENGINE=rust`.

**Activation integrity:** no cumulative native counters. Mechanism exercised when treatment `SearchAgent.choose` completes with `depth2_objective=empirical_win_prob` and fixed work (below).

## Local court

**Fixtures (12):** 101910007, 101910017, …, 101910117.

**Generation:** `Game.new(seed=fixture_seed)` then **4** greedy plies; decision with **bag ≥ 7**.

**Search seed:** `fixture_seed ^ 0x1019A000`. **Held-out regret:** 32 shared racks, seed `fixture_seed ^ 0x1019B000`.

**Forbidden fixture families:** 101810xxx, 101710xxx, 101210xxx–101610xxx, 100110xxx–100710xxx, 9981xxxx, 9971xxxx, 996*, M-951 bag-empty public states, official **20301435–20301474** and retired Macondo blocks.

## Prospective gates

**Correctness:** M-1019 focused pytest; repeatable actions; `simulations==768`, no fallback, no cap; all root moves legal.

**Effect:** action change **≥ 3 / 12**; mean held-out spread regret reduction **≥ 0.25**.

**Cost:** root wall geomean ratio **≤ 1.35**; worst position **≤ 2.0**.

**Disposition:** fail → **NO ADVANCE**; no engine revert required (no cycle-owned Rust hunks); retain evidence. Pass → retain as documented opt-in flag only; Macondo **v0.13.8** `macondo-level5-prob` only under separate prereg with fresh seeds **20301475+** if effect gates justify expense.

## Artifacts

- Runner: `mitsake/scripts/m1019_depth2_empirical_win_prob_local_screen.py`
- Tests: `mitsake/tests/test_m1019_depth2_empirical_win_prob_screen.py`
- Results: `M-1019_profile.json`, `M-1019_profile.md`, closeout after execute.
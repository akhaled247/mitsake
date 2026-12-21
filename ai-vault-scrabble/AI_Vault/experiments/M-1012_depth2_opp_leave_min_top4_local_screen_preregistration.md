# M-1012 — depth-2 opponent leave-min top-4 reply vs max-score (local seedless screen)

**Status:** CLOSED **GATES_FAILED** / **NO ADVANCE** (2026-12-13). Closeout `M-1012_depth2_opp_leave_min_top4_closeout.md`; profile `M-1012_profile.json` / `M-1012_profile.md`. Mechanism hunks reverted post-screen.

## Novelty audit

| Candidate | Verdict |
| --- | --- |
| M-1011 `spread_min_top4` | **INTEGRITY FAIL** — instrumentation only; mechanism reverted |
| M-1007 `threat_min_top4` | **closed** — min our static-equity counter among top-4 |
| EX-224 / `counter_search*` | **closed family** |
| EX-265 `lead_flip_extension` | **Macondo ambiguous** — not retuned here |
| EX-215/216 stochastic reply top-K | **closed** |
| M-1005 partial CRN | **retained opt-in** — rack draw, not reply policy |
| EX-231 / M-1010 bingo quiescence | **closed** |

**New mechanism:** `depth2_inner_eval=opp_leave_min_top4` — among the opponent’s top-**4** **score** replies, select the reply that **minimizes** opponent **KLV leave** retained on rack after the play (no counter-search, no static-equity threat overlay).

## Motivation

M-995/M-996 costly losses show large negative spreads after high-scoring opponent turns. Shaping the **simulated opponent rack** after reply (weaker retained tiles) is a cheaper innerply change than spread-min counter search or equity-threat overlays, with plausible spread proxy gain per thinking time.

## Arms

| Arm | `depth2_inner_eval` |
| --- | --- |
| Control | `score` |
| Treatment | `opp_leave_min_top4` |

**Court:** serial **12×64**, `depth2_objective=spread`, `equity_score_union`, `reply_eval=max_score`, `rollout_depth=2`, `rollout_depth_ms_cap=3_600_000`, uniform allocator, no `pair_trial_samples`, one worker, `SCRABBLE_ENGINE=rust`.

**Fixtures (12):** 101210007, 101210017, …, 101210117 (greedy 4 plies, bag ≥ 7).

**Search seed:** `fixture_seed ^ 0x1012A000`. **Held-out regret:** 32 shared racks, seed `fixture_seed ^ 0x1012B000`.

**Forbidden cohorts:** 100110xxx–101110xxx, 9981xxxx, 9971xxxx, official Macondo blocks.

## Activation instrumentation (prospective)

Per arm, record `last_opp_leave_min_top4_nonmax_activation_count()` **immediately before and after** each `SearchAgent.choose()`; store **`after − before`** (per-decision delta). Counter increments only when chosen reply ≠ max-score reply among top-4. Control deltas must be **0** every position.

## Gates

**Correctness:** focused M-1012 pytest **pass** after native rebuild; repeatable actions; 768 simulations/arm; no cap/fallback; control activation delta **0** all positions; treatment activation **> 0** on **≥ 6 / 12** positions.

**Effect:** action change **≥ 3 / 12**; mean held-out spread regret reduction **≥ 0.25** (position-mean).

**Cost:** root wall geomean ratio **≤ 1.35**; worst position **≤ 2.0**.

**Disposition:** fail → scoped revert of M-1012 hunks only, keep artifacts. Pass → retain opt-in; no default.

## Commands

```text
cd mitsake
.\.venv\Scripts\maturin develop --release
.\.venv\Scripts\python.exe -m pytest tests/test_m1012_depth2_opp_leave_min_top4_screen.py -q
.\.venv\Scripts\python.exe scripts\m1012_depth2_opp_leave_min_top4_local_screen.py --validate-only
.\.venv\Scripts\python.exe scripts\m1012_depth2_opp_leave_min_top4_local_screen.py --execute
```

Uncertainty: 12-position held-out spread proxy; not Macondo strength; no formal power calculation.

## Artifacts

- Runner: `mitsake/scripts/m1012_depth2_opp_leave_min_top4_local_screen.py`
- Tests: `mitsake/tests/test_m1012_depth2_opp_leave_min_top4_screen.py`
- Results: `M-1012_profile.json`, `M-1012_profile.md`, closeout on disposition.
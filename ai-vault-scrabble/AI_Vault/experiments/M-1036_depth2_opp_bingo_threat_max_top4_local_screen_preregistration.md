# M-1036 — depth-2 opponent bingo-threat-max top-4 reply vs max-score (local seedless screen)

**Status:** REGISTERED (2026-12-13, before implementation / execute).

## Motivation

Depth-2 trials use a single max-score opponent reply. When several high-score replies exist, the line that **opens a bingo lane** for the sampled opponent rack is tactically sharper. EX-261 documented bingo-legality after reply/refill; this cycle tests **reply selection only** (no selective depth-4 extension).

## Mechanism

| Arm | `depth2_inner_eval` |
| --- | --- |
| Control | `score` |
| Treatment | `opp_bingo_threat_max_top4` |

**Treatment:** top-4 score replies → post-reply board + opponent rack → `rack_has_legal_bingo` → pick **max** threat (1 > 0); ties → highest score. Own-response max-score. Telemetry: `last_opp_bingo_threat_max_top4_activation_count` increments when chosen reply ≠ top-1 score reply.

**Shared court:** `rollout_depth=2`, `candidates=12`, `trials=64`, `rollout_depth_ms_cap=3_600_000` (no practical deadline; **768** full trials/arm target), `candidate_pool=equity_score_union`, `reply_eval=max_score`, `depth2_objective=spread`, `depth2_transition=legacy`, `search_depth2_allocator=uniform`, no partial CRN / pair trials, `SCRABBLE_ENGINE=rust`.

## Fixtures

**12 seeds:** **103610007 … 103610117** (step 10). **4** greedy warm-up plies; decision with **bag ≥ 7**.

**Search seed:** `fixture_seed ^ 0x1036A000`. Held-out regret: **32** racks, seed `fixture_seed ^ 0x1036B000`.

**Forbidden:** runner `seed_exclusion_errors()` (includes **103510xxx** / prior M-103x cohorts). **No** official Macondo seeds (**20301475** not invoked).

## Gates (outcome-blind)

**Correctness:** focused pytest; repeatable actions; **768** simulations/arm; no fallback; no cap hit; control activation **0**; treatment activation **> 0** on **≥ 6 / 12** positions.

**Effect:** root action differs **≥ 3 / 12**; mean held-out spread regret reduction **≥ 0.25**.

**Cost:** root wall geomean ratio **≤ 1.35**; worst **≤ 2.0**.

**Disposition:** fail → scoped revert of `opp_bingo_threat_max_top4` hunks only; pass → retain opt-in; no default/Macondo/commit.

## Validation

```text
cd mitsake
.\.venv\Scripts\maturin develop --release
.\.venv\Scripts\python.exe -m pytest tests/test_m1036_depth2_opp_bingo_threat_max_top4_screen.py -q
.\.venv\Scripts\python.exe scripts/m1036_depth2_opp_bingo_threat_max_top4_local_screen.py --validate-only
.\.venv\Scripts\python.exe scripts/m1036_depth2_opp_bingo_threat_max_top4_local_screen.py --execute
```

Runner writes `M-1036_process_status.json`; capture stdout/stderr to `M-1036_execute_stdout.log` / `M-1036_execute_stderr.log`. **No** `--overwrite` on profile (single shot).
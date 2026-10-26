# M-215 — Search-core reply calibration synthesis

**Phase:** `S-SEARCH-CORE-REPLY-CAL` **DONE** (2026-10-25)  
**Lead court:** **EX-182** unchanged (no **EX-204** panel).

## Tracks delivered

| Track | Outcome |
| --- | --- |
| **A** Search-isolated replay (M-206, M-210) | Harness v3 + contract; smoke `search_moves_stable` **false** (documented pins) |
| **B** v2b harvest (M-207) | **44** train rows with `macondo_reply` (≥40 bar) on `20263571`–`20263574` |
| **B** Reply-ply fit (M-208) | `calibration_reply.py` + `m140 --v3-reply`; [`M-208_offline_reply_fit_v3_memo.md`](M-208_offline_reply_fit_v3_memo.md) |
| **C** Reply hook + **EX-204** (M-209–M-213) | **HALT** — [`M-209_reply_hook_go_no_go.md`](M-209_reply_hook_go_no_go.md) |
| **Guardrail** (M-214) | **Skipped** — no Track C strength run |

## Calibration science (M-208 / M-209)

| Metric | Train (22 replayable / 44 labeled) | Held-out `20263575` (4 rows) |
| --- | ---: | ---: |
| `rollout_max_score_reply_match_rate` | **0.0%** | **0.0%** |
| `rollout_max_equity_reply_match_rate` | **4.55%** | **0.0%** |
| M-209 GO bar | **15%** — **not met** | — |

Documented offline proposal `search_depth2_macondo_reply_weight=1.0` is **not** promoted; knob was not implemented in rust.

## Strength vs `macondo-simming`

**EX-204** not run (M-209 **HALT**). No new mean spread (95% CI) from this phase.

## Ladder

Rung 13 remains **BLOCKED** — no **`significant_win`**. Owner reopen of M-193 did not yield a shippable narrow reply hook on calibration evidence.

## Pytest

`python -m pytest --tb=line --override-ini addopts= -q` exit **0** — **396 passed**, 1 skipped (2026-10-25).

## Owner next (out of loop)

1. Reduce harvest/replay drift (M-147 / search-isolated stability) before re-fitting reply labels.  
2. New hypothesis + prereg if revisiting reply lever (not leave-weight; EX-200/EX-203 lesson).  
3. Rungs 14–18 deferred per `tasks/todo.md` until ladder clear.

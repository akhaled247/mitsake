# M-209 — Reply hook go/no-go (Track C)

**Inputs:** [`M-208_offline_reply_fit_v3_memo.md`](M-208_offline_reply_fit_v3_memo.md), [`M-208_fit_summary.json`](M-208_fit_summary.json), [`M-205_search_core_reply_cal_charter.md`](M-205_search_core_reply_cal_charter.md) § GO bar

## Decision

**HALT** Track C — do **not** implement M-210–M-213 (rust reply hook, parity, **EX-204** prereg/SC-RUN).

## Criteria (spec SC-D / M-205)

| Path | Bar | Result |
| --- | --- | --- |
| **A** Train `rollout_max_score_reply_match_rate` | ≥ **15%** | **0.0%** on **22** replayable train rows (44 labeled; 22 skipped replay) |
| **A′** Train `rollout_max_equity_reply_match_rate` (informational) | — | **4.55%** (still &lt; 15%) |
| **B** Fixture parity at `w=1.0` | ≥ **80%** on ≥ **2** v2b fixtures | **Not run** — no M-210 hook / `test_m194_narrow_reply_parity.py` |

Held-out seed **`20263575`** (4 rows): **0%** max_score and max_equity match ([`M-208`](M-208_offline_reply_fit_v3_memo.md) § Held-out).

## Rationale

Offline reply-ply calibration does not justify shipping `search_depth2_macondo_reply_weight` to a strength panel: greedy **max_score** never matches Macondo simming reply notation on the replayable train slice, and the equity proxy grid peaks at **4.55%** at `w=1.0` (M-208 proposed weight is for documentation only, not adoption).

Engineering from Tracks A–B remains: search-isolated harness (**M-206**/**M-210** contract), v2b train harvest (**M-207**), reply metric pipeline (**M-208**).

## Downstream

| Task | Action |
| --- | --- |
| M-210–M-213 | **Skip** (this memo) |
| M-214 | **Skip** (no EX-204 run) |
| M-215 | Phase synthesis + pytest; rung 13 disposition |

**Ladder:** Rung 13 **BLOCKED** unchanged — no **`significant_win`**.

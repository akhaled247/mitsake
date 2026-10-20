# EX-162 — rung 13 improvement: **`equity_score_union` pool** vs `macondo-simming`

**Preregistered:** 2026-10-18 (session 73)

## Rationale

Budget knobs (EX-159/160) crushed at SC-RUN. **Candidate support:** union pool adds score-feasible moves to equity top-k before depth-2 evaluation (cf. EX-143/144 on level-5).

## Court (single knob vs EX-153)

| Parameter | EX-153 | EX-162 |
| --- | --- | --- |
| `search_candidate_pool` | `equity` | **`equity_score_union`** |
| Other EX-151 kwargs | unchanged | unchanged |

## Seeds

SC-RUN: `20263201` … `20263204`; prefix `20263201` … `20263210`.

## STOP

SC-RUN crushed → no prefix.

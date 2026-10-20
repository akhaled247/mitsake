# EX-160 — rung 13 improvement: **trials=8** vs `macondo-simming`

**Preregistered:** 2026-10-18 (session 73, post EX-159 SC-RUN **crushed**)

## Rationale

EX-153 crushed at 1200 ms cap; EX-159 SC-RUN crushed at 1800 ms cap (**−59.5**). **Monte Carlo variance reduction:** double reply samples per candidate (bias–variance trade vs nested-MC opponent).

## Court (single knob vs EX-153)

| Parameter | EX-153 | EX-160 |
| --- | --- | --- |
| `search_trials` | 4 | **8** |
| `search_rollout_depth_ms_cap` | 1200 | 1200 (unchanged) |

## Seeds

SC-RUN: `20263181` … `20263184`; prefix `20263181` … `20263190`.

## STOP

SC-RUN crushed (mean ≤ −40) → no prefix; try next preregistered knob only.

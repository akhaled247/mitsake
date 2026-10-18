# EX-080 — MITSAKE depth compare vs level5-prob (M-0)

Status: **preregistered** before run.

## Hypothesis

Paired Δspread (depth-2 − depth-1) on identical seeds vs `macondo-level5-prob` sets `ladder_search_depth` for simming ladder per `tasks/plan.md` (ENABLE-era MITSAKE; superseded by NWL23-MACONDO-ELITE).

## Arms

| Arm | `rollout_depth` | `rollout_depth_ms_cap` |
| --- | --- | --- |
| Control (d1) | 1 | 2500 |
| Treatment (d2) | 2 | 1200 |

Champion trials=4, candidates=6. `SCRABBLE_ENGINE=rust`.

## Seeds

`20262191` … `20262200` (10 games).

## Gates (depth compare)

- **CONTINUE:** mean Δ ≥ +5 and 95% CI lower > 0 → `ladder_search_depth=2`
- **BREAKOUT:** mean Δ ≤ 0 or CI upper ≤ 0 → `ladder_search_depth=1`
- **ambiguous:** else; no depth policy change

## Notes

ENABLE1 leaves: NWL23 borrow via `scripts/vendor_macondo_enable1_leaves.py`. Simming endgame uses NO_EG bot fallback when bag empty (ENABLE1 alphabet gap).

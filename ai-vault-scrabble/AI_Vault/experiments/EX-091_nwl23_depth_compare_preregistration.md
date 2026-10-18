# EX-091 — NWL23 depth compare vs level5-prob

Status: **preregistered** before run.

## Hypothesis

Paired Δspread (depth-2 − depth-1) on identical seeds vs `macondo-level5-prob` sets `ladder_search_depth` for NWL23 fast-ladder arms (EX-092–096), mirroring EX-080 gates on ENABLE.

## Arms

| Arm | `rollout_depth` | `rollout_depth_ms_cap` |
| --- | --- | --- |
| Control (d1) | 1 | 2500 |
| Treatment (d2) | 2 | 1200 |

Champion trials=4, candidates=6. `SCRABBLE_ENGINE=rust`. NWL23 lexicon + CGP (`macondo-cgp-bot`).

## Seeds

`20262271` … `20262280` (10 games).

## Gates (depth compare)

- **CONTINUE:** mean Δ ≥ +5 and 95% CI lower > 0 → `ladder_search_depth=2` for ladder kwargs
- **BREAKOUT:** mean Δ ≤ 0 or CI upper ≤ 0 → `ladder_search_depth=1`
- **ambiguous:** else → **default depth-1** for ladder (EX-080 / MITSAKE precedent)

Harness: `scripts/ex_macondo_depth_compare.py`.

## Non-goals

Champion default change; claiming ENABLE EX-080 transfers to NWL23.

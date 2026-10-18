# EX-068 — S4 improvement: trials 8 vs champion 4 (level5 re-probe)

Status: **preregistered** before run (follow-on if EX-050 SC-RUN fails).

## Rationale (cross-discipline)

Hidden-rack POMDP value is estimated by Monte Carlo trials. **LEVEL5_PROBABILISTIC** adds policy stochasticity on the opponent side; raising our particle count (trials **4→8**) reduces estimator variance without deepening the game tree (cf. SMC sample size vs bias–variance).

## Hypothesis

On a **new** 10-game prefix vs `macondo-level5-prob`, `SearchAgent` with **trials=8** (candidates=6 unchanged) yields **significant_win** per `classify_prefix_panel` where EX-060 (trials=4) was **ambiguous**.

## Protocol

- EX-043 / `s4_macondo_climb.py` with `--search-trials 8`
- Opponent: `macondo-level5-prob`
- Engine: `SCRABBLE_ENGINE=rust`
- Champion otherwise unchanged (depth-1, legacy)

## Seeds

| `base_seed` | `games` |
| --- | --- |
| `20262091` | 10 (`20262091` … `20262100`) |

## Success

| Outcome | Rule |
| --- | --- |
| Ladder | `classify_prefix_panel` = **significant_win** |
| Non-goals | Default champion trials change without adoption |

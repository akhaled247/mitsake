# EX-119 — NWL23 formal rung 1: 40-game main `candidates=12` (post EX-114)

## Hypothesis

EX-118 10-game prefix: mean **−7.0** (best post EX-114), score-rate 0.6, **ambiguous**. Wider candidate pool may surface rollout overrides that beat static HASTY when variance averages out on 40 games.

**Single knob:** `search_candidates=12` (trials=4, depth-1 champion otherwise).

## Panel

| Field | Value |
| --- | --- |
| Opponent | `macondo-hasty-cgp` |
| Seeds | `20262671` … `20262710` (40 games) |
| `SCRABBLE_ENGINE` | `rust` |

## Gate

**significant_win** on `classify_prefix_panel` (mean ≥ +8, CI lower > 0).

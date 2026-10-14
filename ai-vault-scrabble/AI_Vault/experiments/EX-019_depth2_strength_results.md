# EX-019 results — depth-2 strength

Recorded 2026-10-13 session 23. Decision: **invalid**. Combined wall **1361.38 s > 1200 s**. No adoption. The paired spread below is the arithmetic on the JSON. It is **not** a strength verdict and does not reject or support HY-016.

Preregistration: `EX-019_depth2_strength_preregistration.md`. Profile gate cited from EX-018 (native ratio 1.025, estimate ~1016 s) because `agents.py` SHA-256 still `bef261e9c766868bfaddbfa3d325544ecffae4a4946ab89bda4eba03ad64f46b`.

## Source

- HEAD `5365d37c90b3f7c6a443c2c637227797fca8c586`, dirty. Both arms on that tree. No edit between arms.
- `SCRABBLE_NATIVE=1`. `movegen_backend=native` both files.
- Pytest before the match: `python -m pytest -q --tb=line` exit 0, and the same with `SCRABBLE_NATIVE=1` exit 0 (171 collected, 2 skipped).

## Match configuration

40 games, seed base 20261010, ENABLE, `wespa_double`, 6×4, `max_score`, `legacy`, exact endgame on, pair and isolated flags false. Control depth 1. Treatment depth 2, cap 2500 ms.

| Arm | W–D–L | Mean spread_a | total_wall_seconds | File |
| --- | --- | --- | --- | --- |
| Control | 17–0–23 | −30.95 | 485.114 | `EX-019_search_vs_heuristic_depth1_control_2026-10-13.json` |
| Treatment | 21–0–19 | −5.70 | 876.268 | `EX-019_search_vs_heuristic_depth2_treatment_2026-10-13.json` |

Combined wall **1361.38 s**. Truncated games: 0. Pairing keys: 40/40 agree. Control `spread_a` and `end_reason` match `EX-014_search_vs_heuristic_control_2026-10-13.json` on every game. Control depth-2 counters are 0.

Treatment counters (sum over games): `depth2_trials_full` 11070, `depth2_trials_fallback_depth1` 666, `depth2_cap_hits` 81.

## Observed paired Δ (not a verdict)

Δ = treatment `spread_a` − control `spread_a`. n = 40. Mean **+25.25**. Sample SD **134.82**. SE **21.32**. 95% interval **−16.53 to +67.03**. Games with Δ ≠ 0: **40**.

The interval includes 0, so the written adoption bar would have failed even if the run were valid. That sentence does not convert this file into a rejection. The invalid-run rule in the preregistration comes first.

## Why the estimate missed

EX-018 scaled a depth-1 anchor by the three-fixture native wall ratio 1.025. This match’s treatment/control wall ratio is 876.268 / 485.114 = **1.807**. The cap bound on 81 decisions; most of the extra time is completed depth-2 trials (11070), which the three fixtures do not represent.

## What follows

Do not raise the 1200 s ceiling for these seeds. Do not rerun seed base 20261010 as a strength trial. A later id may time a short prefix on **other** seeds and may lower the cap, but only in a preregistration written before that match.

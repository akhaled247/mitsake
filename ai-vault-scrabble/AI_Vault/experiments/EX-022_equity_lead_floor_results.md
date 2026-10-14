# EX-022 results — equity lead floor

Recorded 2026-10-13. **No adoption.** Treatment mean spread **−0.675**. 95% CI **−31.28 to +29.93**. Combined wall **1339.8 s > 1200 s**. Default `equity_lead_floor` stays **off**.

`T` was frozen before the match as the median override lead on seed 20261130: **9.55** (`EX-022_lead_calibration_2026-10-13.json`, 45 leads).

## Match

Native, 40 games, seed **20261160**, search vs heuristic, 6×4, legacy, max_score, exact endgame on. Pytest exit 0 on both backends before the match.

| Arm | W–D–L | Mean spread_a | 95% CI | Wall |
| --- | --- | --- | --- | --- |
| Control, floor off | 18–0–22 | −5.875 | −37.35 to +25.60 | 703.77 s |
| Treatment, floor 9.55 | 20–1–19 | −0.675 | −31.28 to +29.93 | 636.05 s |

Prefix on seed 20261150 estimated 993 s and allowed the match. The match itself exceeded 1200 s. Truncated games: 0.

The +8 bar is missed. The interval includes 0. This file does not authorize a second threshold on seeds 20261130, 20261150, or 20261160.

## What this does not show

It does not show that search beats the heuristic. It does not replace the historical −30.95 on seed 20261010. Control on this new seed was already −5.875.

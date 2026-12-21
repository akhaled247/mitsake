# M-1008 analysis

Paired cluster spread Δ (treatment − control): **−6.96** (95% CI **[−27.91, +13.98]**, n=40 clusters).

Primary pass bar (Δ ≥ +8.0, two-sided 95% CI lower > 0): **false**.

Treatment absolute mean cluster spread vs Macondo: **+40.0** (95% CI **[+21.25, +58.75]**); secondary CI lower > 0: **true** (descriptive; does not pass primary M-1005-vs-control bar).

Control arm mean spread (games): **+46.96**; W-D-L **55-0-25**. Treatment: **+40.00**; **52-0-28**.

## Mitsake game-total decision wall (independent from raw JSON)

Computed from each game’s `full_decision_wall_ms_by_decision` (summed per game), then cluster-mean of seat-swapped pairs; **not** altered game records.

| Metric | Control | Treatment | Paired Δ (treatment − control) |
| --- | --- | --- | --- |
| Mean game-total decision wall | **14.16 s** | **22.40 s** | **+8.24 s** |
| 95% CI (cluster deltas) | — | — | **[−7.87, +24.34]** (n=40) |

Mean decisions per game: **12.3** (control), **12.26** (treatment). Depth-2 cap hits summed over games: **847** (control), **849** (treatment).

**Unavailable in results JSON (not inferred):** process-CPU telemetry; Macondo decision-wall telemetry.

## Integrity (raw JSON)

80 games/arm; 40 paired seeds **20301395–20301434** (**CONSUMED**); complete games; no Macondo `context_error` rows in `games_detail`; decision wall vectors present.
# M756 disposition: 8 versus 32 trials per candidate

## Outcome

The 8-trial baseline and 32-trial uniform treatment completed all four arm-seed clusters with valid CPU telemetry, complete seat-swapped games, and identical initial rack/bag fingerprints between arms within both seeds. Neither arm won any game: W/L was 0?4 in each. Treatment minus baseline paired mean spread was +49.5 points on seed 20297192 and -72.5 on 20297193, for mean paired difference -11.5. With only two seed clusters, this is highly uncertain and does not establish that more trials help or hurt. The tested uniform 32-trial treatment is not selected.

## Cost and search behavior

| Arm | Mean spread | Mitsake/Macondo CPU | CPU ratio | Decision-wall ratio | Full trials | Cap hits | Fallback trials |
|---|---:|---:|---:|---:|---:|---:|---:|
| 8 uniform | -71.0 | 353.1 / 5,818.8 s | 6.1% | 15.5% | 5,824 | 0 | 0 |
| 32 uniform | -82.5 | 1,380.4 / 4,579.7 s | 30.1% | 48.4% | 24,845 | 5 | 147 |

Treatment cost rose about 3.9x in Mitsake CPU and 2.5x in observed decision wall, while the opponent's CPU use differed between arms because later game trajectories diverged. The 32-trial arm hit the registered 6-second cap on five decisions and moved 147 trials to depth-1 fallback. This confirms that the nominal 4x setting does not translate into a clean 4x completed depth-2 workload.

## Interpretation

The uniform-budget hypothesis receives no positive support from two seed clusters. Variability across seeds was large, and both budgets lost all four games, so this is a small exploratory negative signal, not a reliable rejection or a strength estimate. Increasing uniform trials spends substantially more of the available CPU and reaches cap/fallback behavior. Preserve the negative result; do not repeat 32-uniform unchanged.

The next mechanism is equal-budget paired sequential halving (`search_depth2_allocator="paired_sequential_halving"`), already implemented and covered by exact-budget unit fixtures but not yet established in whole-game play. Compare it against uniform allocation at a fixed 32-trial total and retain the 8-trial baseline for curve context. The falsifiable prediction is lower paired spread regret or improved score spread at the same planned evaluation budget, with no worse CPU/time efficiency; failure to improve or increased cap/fallback rates rejects this advancement. This remains exploratory.

## Integrity and seed ledger

All four arm-seed cells completed with no truncated games. CPU sampler coverage passed for every cell, and paired initial rack/bag fingerprints matched exactly. Seeds 20297192 and 20297193 were used by both preregistered arms within this single M756 paired experiment and are retired. The next fresh official seed is 20297194. No promotion/default change.

## Reproduction and artifacts

```powershell
.\mitsake\.venv\Scripts\python.exe .\mitsake\scripts\m756_run_cluster.py --seed 20297192 --budget baseline8
.\mitsake\.venv\Scripts\python.exe .\mitsake\scripts\m756_run_cluster.py --seed 20297192 --budget expanded32
.\mitsake\.venv\Scripts\python.exe .\mitsake\scripts\m756_run_cluster.py --seed 20297193 --budget expanded32
.\mitsake\.venv\Scripts\python.exe .\mitsake\scripts\m756_run_cluster.py --seed 20297193 --budget baseline8
```

Raw panels, turn traces and process records are under `M-756_data/<arm>/<seed>/`. Aggregate is `M-756_aggregate.json`; frozen protocol/source and seed accounting are in the matching M756 preregistration, source freeze and reservation JSON.

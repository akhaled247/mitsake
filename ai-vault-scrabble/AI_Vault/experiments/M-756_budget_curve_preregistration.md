# M756 preregistration: first development budget-curve contrast

**Question:** does increasing Mitsake's native parallel rollout budget from 8 to 32 trials per candidate improve score spread against pinned Macondo v0.13.9 SIMMING, and what CPU/decision-wall cost does it add? Exploratory development study only.

## Hypothesis and mechanism

At fixed root candidate support and search model, allocating four times as many depth-2 rollout trials reduces Monte Carlo selection error and improves competitive spread. It should increase Mitsake process CPU and decision wall while remaining below the opponent's per-game resource use. Falsifiers include no paired spread improvement, a material decline, invalid CPU coverage, frequent 6000ms cap/fallback behavior, or decision-wall cost at/above Macondo. These two seed clusters are not enough for a superiority claim.

## Frozen arms

- **Baseline:** M752/M755 profile, 8 trials per candidate.
- **Expanded:** same package with 32 trials per candidate. This is the only treatment change.
- Both use `equity_score_union`, the 12-candidate parameter, rollout depth 2, 6000ms depth-2 cap, legacy fixed parallel root policy, exact-endgame threshold 6, NWL23, 16 native workers, pinned Macondo v0.13.9 `SIMMING_BOT`, 16 expected Macondo workers, and identical host/harness. No production default changes.
- Paired arms use the same official seed per cluster and preserve the same initial search rack, opponent rack and bag. Each arm has its own one-shot process and two seat-swapped games. Later draws can diverge after different actions.
- M756 runner sums live-cached CPU across the complete non-helper process tree and Macondo helper PIDs. CPU is valid only if collector PIDs include the launcher and Python child, helper PID count matches traced Macondo turns, and both CPU totals are positive. A CPU coverage failure stops collection; do not continue with a broken sampler.

## Cohort, order and analysis

Two fresh official seed clusters, 20297192 and 20297193, are each run once in both arms (8 scheduled games). Reusing these two seed values across arms is the preregistered paired-budget design; no other study may reuse them. Within each seed, run baseline then expanded for 20297192, and expanded then baseline for 20297193. Each arm-seed cluster is one-shot; no retries or replacements. The next fresh seed after this study is 20297194.

Primary metric: per-seed paired difference in the two-game mean spread (expanded minus baseline); report both seed-level deltas and descriptive uncertainty. Secondary metrics: W/D/L, process CPU ratio, per-player decision-wall ratio from streamed turn traces, game wall, cap/fallback counts, full trials and coverage. Require identical initial rack/bag fingerprints across paired arms as a design integrity check. Do not treat this 2-cluster screen as confirmation, alter thresholds after outcomes, or promote defaults.

Any illegal move, incomplete response, seed mismatch, corrupted trace, or watchdog hit retires that arm-seed cell without replacement; if a paired cell is missing, no paired strength comparison is made. Analyze only fully completed pairs.

## Preflight and reproduction

Before seed use, confirm source freeze/hash, compile and `--help`, validate both seeds, and verify positive cached CPU on a short-lived CPU-bound child after exit. Then run serially with the frozen budget labels:

```powershell
.\mitsake\.venv\Scripts\python.exe .\mitsake\scripts\m756_run_cluster.py --seed 20297192 --budget baseline8
.\mitsake\.venv\Scripts\python.exe .\mitsake\scripts\m756_run_cluster.py --seed 20297192 --budget expanded32
.\mitsake\.venv\Scripts\python.exe .\mitsake\scripts\m756_run_cluster.py --seed 20297193 --budget expanded32
.\mitsake\.venv\Scripts\python.exe .\mitsake\scripts\m756_run_cluster.py --seed 20297193 --budget baseline8
```

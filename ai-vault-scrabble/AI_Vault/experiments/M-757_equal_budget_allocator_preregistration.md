# M757 preregistration: uniform versus equal-budget paired sequential halving

**Question:** under an identical 96 rollout-evaluation budget per depth-2 root decision, does paired sequential halving improve whole-game spread or resource use relative to uniform allocation? Exploratory only.

## Evidence and mechanism

M756's uniform 32-trial treatment cost 3.9x the baseline-8 Mitsake CPU and hit the 6-second cap on five decisions with 147 fallback trials, while its two-seed paired spread effect averaged -11.5 points with opposing seed directions. Do not repeat uniform-32 unchanged. The existing paired sequential-halving allocator (M378/M381) redistributes the same 96 candidate evaluations across rounds, exposing all 12 candidate roots early and directing more later samples to surviving roots. The hypothesis is that this allocation improves action quality at the same nominal rollout budget. Falsify if it worsens paired score spread, fails to preserve exact equal budget/root coverage, or costs more without a strategic benefit.

## Frozen arms

- Control: 8 depth-2 trials per candidate with `search_depth2_allocator="uniform"` and serial rollout execution.
- Treatment: 8-trial parameter with `search_depth2_allocator="paired_sequential_halving"`, also serial. Existing validation limits this allocator to the frozen 12-candidate 8/12-trial court and disallows parallel rollouts; both arms therefore disable Mitsake parallel rollouts and share the same candidate pool/profile. Candidate support `equity_score_union`, 12-candidate parameter, depth 2, score inner evaluation, legacy transition, 6000ms cap, spread objective, NWL23 and all other common SearchAgent settings are frozen. Macondo remains pinned v0.13.9 `SIMMING_BOT`, NWL23, 16 expected workers. Hardware is the same 16-logical-CPU host; actual Mitsake execution is serial in both arms.
- The exact per-root schedule for the treatment is checked by existing M378 tests: 12 roots, exactly 96 evaluations, visits `[2,2,2,2,2,2,6,6,6,14,26,26]`.

## Cohort and analysis

Use two fresh official Macondo seeds, 20297194?20297195, in both arms (8 scheduled games). Within each seed, preserve initial racks/bag and run seat-swapped two-game clusters. Each arm-seed cell is one-shot and independently fault-contained; no retries or replacements. The next fresh seed after the reserved block is 20297196. Run serially in fixed order: uniform then halving for seed 194; halving then uniform for seed 195.

Primary metric: per-seed paired difference in two-game mean spread (halving minus uniform). Report both seed effects and uncertainty descriptively; two clusters cannot confirm strength. Secondary: W/D/L, complete depth-2 trials, cap/fallback events, collector CPU, per-turn decision wall, Macondo helper CPU/decision wall, game wall, root coverage and cross-arm initial rack/bag fingerprints. CPU is valid only if collector and Macondo process-tree coverage gates pass. This study compares allocation under serial Mitsake execution; it cannot establish performance for parallel rollout mode.

Integrity failure (illegal move, incomplete response, seed mismatch, corrupt trace, watchdog) retires that arm-seed cell without replacement; an incomplete pair receives no paired strength comparison. Do not tune thresholds or promote defaults. If M757 supports the allocator, a separate integration is needed before claiming gains in the 16-worker M752 package.

## Preflight and reproduction

Before seed use, run the existing focused exact-budget allocator check, compile/inspect the runner, validate seeds and test live CPU retention on a short-lived CPU-bound subprocess. Then run from repository root:

```powershell
.\mitsake\.venv\Scripts\python.exe .\mitsake\scripts\m757_run_cluster.py --seed 20297194 --arm uniform8_serial
.\mitsake\.venv\Scripts\python.exe .\mitsake\scripts\m757_run_cluster.py --seed 20297194 --arm paired8_serial
.\mitsake\.venv\Scripts\python.exe .\mitsake\scripts\m757_run_cluster.py --seed 20297195 --arm paired8_serial
.\mitsake\.venv\Scripts\python.exe .\mitsake\scripts\m757_run_cluster.py --seed 20297195 --arm uniform8_serial
```

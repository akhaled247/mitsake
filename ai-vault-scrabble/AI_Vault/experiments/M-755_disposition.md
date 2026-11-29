# M755 disposition: 16-worker SIMMING screen with validated process CPU

## Plain-language summary

The frozen M752 opt-in search package completed all four reserved seat-swapped seed clusters against pinned Macondo v0.13.9 `SIMMING_BOT`. Mitsake won 5 of 8 games and averaged +35.1 points per game. The cluster-aware 95% t interval for paired mean spread is -63.3 to +133.5 points, so this exploratory sample does not establish a strength advantage. CPU and decision-wall accounting both show the tested Mitsake package used less compute than Macondo: 3.8% of Macondo process CPU and 9.2% of Macondo move decision wall in aggregate. This is not a promotion result, and no production defaults or champion settings changed.

## Frozen experiment and integrity

- Four fresh clusters: seeds 20297188?20297191, two seat-swapped games per cluster; all 8 games completed without truncation.
- Exact M752 treatment: 16 native rollout workers, 12-candidate parameter with `equity_score_union`, 8 trials/root, depth 2, 6000ms cap, legacy fixed parallel root policy, exact-endgame threshold 6; NWL23.
- Opponent: pinned Macondo v0.13.9 `SIMMING_BOT`, NWL23, standard Stop99/endgame dispatch; 16 expected Go workers.
- Every cluster passed CPU sampler coverage: observed helper process count exactly matched Macondo turns (24, 26, 25, 24); collector process tree included 4 non-helper PIDs. All CPU totals were positive. All panels contain two completed games and trace seed matches.
- Across games: 196 turn rows, 13,000 full depth-2 trials, zero registered cap hits and zero depth-2 fallbacks.
- Source, binary, lexicon, opponent and collector hashes are in `M-755_source_freeze.json`; per-cluster raw artifacts are under `M-755_data/<seed>/`.

## Outcomes

| Seed cluster | Paired mean spread | W?L | Mitsake/Macondo CPU seconds | CPU ratio | Decision-wall ratio |
|---:|---:|---:|---:|---:|---:|
| 20297188 | -52.0 | 1?1 | 181.05 / 2,109.38 | 8.58% | 22.00% |
| 20297189 | +34.5 | 1?1 | 254.03 / 2,891.95 | 8.78% | 20.83% |
| 20297190 | +83.0 | 1?1 | 301.84 / 8,572.53 | 3.52% | 8.18% |
| 20297191 | +75.0 | 2?0 | 209.20 / 11,249.63 | 1.86% | 4.78% |

Pooled game W/D/L was 5/0/3; mean spread +35.125 (range -153 to +182). Across the four independent seed clusters, paired mean spread was +35.125, SD 61.84, and a descriptive 95% t interval was [-63.28,+133.53]. The interval is broad and includes no advantage.

Aggregate Mitsake/Macondo process CPU was 946.13/24,823.48 seconds (ratio 0.0381). Summed decision wall from per-turn trace was 167.23/1,818.56 seconds (ratio 0.0920). Total wall across the eight game panels was 1,985.87 seconds. These are descriptive resource ratios from this fixed package/opponent cohort, not proof of a Pareto improvement; later moves and draws diverged after the common initial racks.

## Interpretation and next experiment

M752 worker scaling remained correct and opt-in. M755 shows feasible whole-game operation and substantial unused CPU budget relative to this pinned opponent, but competitive uncertainty is too wide to establish superiority. M753's single cluster and M754's flawed CPU accounting are retired; neither may be pooled into M755. M754 demonstrated why process CPU must be summed across the launcher and child process tree.

Next: preregister M756 as a development strength-versus-time curve, varying Mitsake search budget against the same frozen opponent while keeping worker count/hardware fixed. Choose a budget/package only from development data, then freeze it and use fresh independent clusters for confirmation. Start from the next fresh official seed 20297192; no M756 seeds are reserved yet. Keep the champion and production defaults unchanged.

## Reproduction

From repository root, after installing the frozen environment:

```powershell
.\mitsake\.venv\Scripts\python.exe .\mitsake\scripts\m755_run_cluster.py --seed 20297188
```

Repeat serially for 20297189?20297191. These one-shot seeds are consumed; the collector refuses to overwrite existing cluster directories. See `M-755_seed_reservation.json` and `M-755_sampler_preflight.json` for seed accounting and validation.

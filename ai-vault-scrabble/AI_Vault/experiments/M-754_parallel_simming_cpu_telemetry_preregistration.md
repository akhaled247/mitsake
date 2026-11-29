# M754 preregistration: exploratory SIMMING comparison with live CPU capture

**Purpose:** repair M753's post-exit CPU measurement defect and continue the exploratory screen of the frozen M752 16-worker package against pinned Macondo v0.13.9 `SIMMING_BOT`. Exploratory only; this is not the promotion court.

## Hypothesis and falsification

The M752 opt-in package completes legal whole games against the pinned opponent without exceeding its 6-second depth-2 cap, while live process sampling captures nonzero Mitsake collector and Macondo helper CPU. The two-player seat-swapped wins/spreads are descriptive, not strength proof. Falsify telemetry feasibility if the sampler cannot retain process CPU totals after child exit or systematically misses helper processes; falsify game feasibility if games fail integrity, time out, or repeatedly fall back at the registered cap.

## Frozen conditions

- Mitsake: M752 source and built native extension; NWL23; 16 native parallel workers; `equity_score_union`, 12-candidate parameter, 8 trials/root, depth 2, 6000 ms cap, legacy fixed parallel root policy, exact-endgame threshold 6; preserve other SearchAgent defaults. No production defaults change.
- Opponent: pinned Macondo v0.13.9 `SIMMING_BOT`, NWL23, source-standard Stop99/endgame/pre-endgame behavior, 16 expected Go workers. Same Windows host.
- Two adjacent seat-swapped games per cluster with preserved initial racks. Later draws may diverge. Each cluster runs in its own collector process, streams turn records, and has 600-second helper and 1800-second cluster watchdogs. No retry or seed replacement.
- The M754 collector caches cumulative CPU times while processes are alive, sampling the collector and recursive descendants every 10 ms, then reports the last observed value by PID after exit. Macondo helper totals sum observed helper PIDs. Missing CPU remains null; it is never represented as zero.

## Cohort and analysis

Reserve four fresh official Macondo seed clusters, 20297184?20297187, two games each. Clusters are independently one-shot: a completed or failed cluster is retired, and uninvoked reserved clusters remain eligible to run under this preregistration. No repeated peeking, tuning, or replacement. The next fresh official seed after the full reserved block is 20297188.

Capture complete-game spreads/W-D-L, game and decision wall, worker jobs, cap/fallback counts, process CPU by cluster, helper PID coverage, turn traces and integrity. Report all cluster outcomes with uncertainty. Interpret competitive direction only descriptively if at least two complete clusters finish; do not claim superiority from this exploratory cohort. A CPU ratio is reported only if both process CPU fields are valid and nonzero for every included cluster.

Any illegal move, state-hash mismatch, incomplete helper response, seed mismatch, corrupt trace or watchdog hit retires that cluster without partial outcome analysis. Telemetry failure invalidates resource comparison but does not erase otherwise complete game outcomes. No promotion or default change is authorized.

## Sampler feasibility check

Before seed use, run the collector's process-CPU caching logic against a short-lived CPU-bound child and confirm a positive cached value remains after process exit. Also compile the runner and inspect `--help`. The checker and exact output are logged in the M754 disposition.

## Reproduction

After source freeze and seed reservation, run serially from the repository root:

```powershell
.\mitsake\.venv\Scripts\python.exe .\mitsake\scripts\m754_run_cluster.py --seed 20297184
```

Repeat only for the remaining reserved seeds, each at most once, after inspecting and recording the prior cluster.

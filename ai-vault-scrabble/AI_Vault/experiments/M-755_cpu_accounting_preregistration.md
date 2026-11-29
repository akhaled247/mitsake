# M755 preregistration: complete process CPU accounting

**Question:** can the M752 16-worker package complete seat-swapped games against pinned Macondo v0.13.9 SIMMING while correctly accounting for CPU across Mitsake's launcher/process tree and Macondo helper processes? Exploratory feasibility only.

## Motivation and falsifiable mechanism

M754 captured Macondo helper CPU correctly (24/24 observed helpers, 6,079.27 CPU seconds), but undercounted Mitsake because it reported only the low-CPU `python.exe` launcher and omitted the `python3.13.exe` child. M755's collector sums cached cumulative CPU for every non-helper process in the recursively sampled Popen tree, while summing helper PIDs separately. The hypothesis is falsified if the complete tree is not observed (at least launcher and Python child), helper PID count differs from Macondo turns in the durable trace, or a summed CPU value is zero/null.

## Frozen game treatment

- Mitsake: unchanged M752 implementation/native module, NWL23, 16 workers, 12-candidate parameter with `equity_score_union`, 8 trials/root, depth 2, 6000 ms cap, legacy fixed parallel root policy and exact-endgame threshold 6. No default changes.
- Opponent: Macondo v0.13.9 `SIMMING_BOT`, NWL23, pinned standard Stop99/endgame behavior and expected 16 workers. Same host.
- Each cluster is a two-game seat swap preserving initial racks. One cluster per process; 600-second helper and 1800-second cluster watchdog; no retries/replacements. Streamed move records are used to check Macondo helper invocation coverage.
- CPU samples are cached every 10ms until exit. Collector CPU is the sum of all observed non-helper PIDs in the recursive collector tree, including launcher and worker Python child. Macondo CPU is the sum of observed helper PIDs. CPU comparison is valid only if collector process count is at least two, all traced Macondo turns map to observed helper PIDs, and both CPU sums are positive.

## Cohort and decision rules

Four fresh official clusters, seeds 20297188?20297191, two games each. Each cluster is independently one-shot; completed/failed clusters retire, uninvoked seeds remain eligible under this preregistration, and no seeds are replaced. The next fresh seed after the block is 20297192. Capture W/D/L, spread, per-game/decision wall, CPU sums, process counts and coverage, cap/fallback counts, traces and protocol integrity. Report uncertainty; even four clusters are exploratory and cannot prove superiority or authorize promotion. At least two complete clusters are required before describing competitive direction. CPU ratios require valid telemetry in every included cluster.

Any illegal move, incomplete response, seed mismatch, truncated/corrupt trace or watchdog hit retires a cluster without partial game outcomes. A sampler coverage failure invalidates CPU comparison; stop the cohort and correct the instrumentation before further seeds. Do not tune on outcomes or change the frozen budget.

## Preflight and reproduction

Before seed invocation, validate the frozen runner hash, Python compilation/help, and its CPU cache with a short-lived CPU-bound subprocess whose positive CPU total remains available after exit. Validate all four seeds against `validate_panel_seeds`. Run serially, inspecting each cluster before invoking the next:

```powershell
.\mitsake\.venv\Scripts\python.exe .\mitsake\scripts\m755_run_cluster.py --seed 20297188
```

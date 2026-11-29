# M753 disposition: exploratory SIMMING cluster

## Outcome

The first and only invoked cluster, seed 20297180, completed both seat-swapped games (2/2, no truncation). The frozen preregistration required retiring the whole reserved one-shot seed block after its first cluster invocation, so seeds 20297181?20297183 are retired unused. This is a feasibility observation only: the preregistered minimum of two complete clusters was not met, and no competitive direction or strength claim is supported.

| Game | Search seat | Mitsake | Macondo v0.13.9 | Mitsake spread | Wall time |
|---|---|---:|---:|---:|---:|
| 1 | First | 502 | 403 | +99 | 91.84 s |
| 2 | Second | 426 | 415 | +11 | 159.22 s |

Observed cluster mean spread was +55 points and W/L was 2/0. The two-game descriptive 95% interval for mean spread is [-31.24, 141.24], consistent with substantial uncertainty. The paired games preserved the same initial search rack, opponent rack, and remaining-bag fingerprints, but later draws diverged as play differed.

## Feasibility and integrity

- Both games ended normally by playout; 45 turn records were durably captured (22 and 23 rows). Each had 11 Mitsake decisions.
- All 22 Mitsake decisions used the configured depth-2 search; 3,008 full trials were recorded across the games, with zero depth-2 fallbacks, zero registered 6-second cap hits, and zero decision-deadline overruns.
- Mitsake's recorded search wall summed to 44.72 s across both games (28.74 s and 15.98 s by game). Full decision wall averaged 2.61 s and 1.45 s per decision respectively. Total game wall was 251.06 s; collector wall was 256.51 s.
- The panel reports complete scores and ordinary move traces, and both seat-swapped games finished. No independent rules-oracle replay was part of this exploratory run; the record supports protocol completion, not a new formal correctness claim.
- Runtime hashes and source freeze are recorded in `M-753_data/20297180/process_record.json` and `M-753_source_freeze.json`.

## Telemetry defect

The preregistered CPU comparison failed. `collector_process_cpu_seconds` is null and `macondo_helper_process_cpu_seconds` is 0 despite 23 helper processes being observed. The runner queried CPU times after process exit; psutil no longer provided usable counters, and the helper process accounting is therefore invalid. Do not use these fields for a CPU budget comparison. Per-game wall time and Mitsake decision wall are available. The defect is in measurement, not evidence that Macondo consumed no CPU.

## Interpretation and follow-up

M752's opt-in worker-count integration ran in whole games without a recorded cap fallback, but this single seed cluster is underpowered and the opponent CPU cost was not measured. No promotion, production-default change, or strength conclusion follows. Keep parallel rollouts opt-in.

Before another SIMMING comparison, implement live cumulative CPU sampling (including recursive descendants and retaining last observed values) and validate it with a short process-tree fixture. Preregister a fresh exploratory cohort on unused seeds beginning at 20297184, with a seed policy whose cluster count and retirement rule agree. Preserve per-game process telemetry. Only proceed to a frozen independent confirmation if the exploratory evidence justifies it.

## Reproduction

From the repository root, with the frozen environment and source files installed:

```powershell
$env:SCRABBLE_ENGINE = 'rust'
$env:MITSAKE_SEARCH_PARALLEL_WORKERS = '16'
$env:MACONDO_CGP_BOT_EXE = (Resolve-Path '.tools/macondo-cgp-bot-v0.13.9.exe').Path
$env:EX043_OPPONENT_VERSION = 'Macondo-v0.13.9-SIMMING_BOT-M753'
.\mitsake\.venv\Scripts\python.exe .\mitsake\scripts\m753_run_cluster.py --seed 20297180
```

The seed is one-shot and already consumed. The command is included for artifact reproduction only; the collector intentionally refuses to overwrite the existing cluster directory.

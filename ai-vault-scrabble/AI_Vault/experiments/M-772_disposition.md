# M772 disposition: direct helper telemetry prototype

**Overall experiment status: invalid under its preregistered resource bound.** The telemetry correctness checks passed, but direct Macondo SIMMING CPU exceeded the 30-second hard budget and the runner did not enforce that cap. No strength claim or Macondo seed result.

## Observations

Five paired trace-off/trace-on NWL23 CGP fixture comparisons passed (5/5): parsed plays, helper stdout/stderr hashes, return code, PID, lifecycle FILETIMEs, nonnegative CPU, and completed one-row trace records matched. The controlled timeout comparison also passed: both paths raised `subprocess.TimeoutExpired` for the same command and 0.2-second timeout; traced cleanup recorded the terminated helper. All 12 frozen inputs matched their source hashes. No Macondo seeds were used and no M770 outcome data was opened.

The five traced SIMMING calls consumed 303.25 summed process CPU seconds over 21.28 seconds summed helper wall time (parallel work explains CPU exceeding wall). This breaches the preregistered 30-second helper CPU cap by about 10x. The runner reported `PASS` because it omitted a CPU-budget check; preserve that raw artifact unchanged, but the registered experiment is **resource-invalid**, not a clean pass. The cap was badly calibrated for SIMMING, and this runner defect is an implementation failure. Do not infer that all resource bounds were respected.

## Mechanism assessment

The opt-in direct-handle path produced exact per-invocation identity and CPU records and preserved observed output behavior on these fixtures. This is encouraging implementation evidence for replacing process-tree CPU polling in a fresh confirmation. It does not establish full confirmation-harness integrity: the registered resource gate failed, the test covered only five static positions, and the runner omitted enforcement. The untraced production path still calls the existing `subprocess.run` unchanged; no default changed.

## Follow-up

Do not repeat M772 unchanged. Before a fresh official-seed confirmation, make a new preregistered, bounded telemetry validation that includes an enforced CPU ceiling calibrated from these measurements, uses fresh held-out fixture positions, and checks every direct trace against the call trace. Alternatively, the harness may enforce a per-cluster aggregate helper CPU limit prospectively. Keep the M752 algorithm package unchanged and retain next fresh official seed 20297304. Any confirmation must reserve fresh seeds and freeze all source before invocation; M770 seeds 20297272-20297303 remain retired.

## Reproduction and artifacts

From `mitsake/`:

```powershell
.\.venv\Scripts\python.exe scripts\m772_direct_helper_telemetry.py --execute --freeze ..\ai-vault-scrabble\AI_Vault\experiments\M-772_source_freeze.json --out ..\ai-vault-scrabble\AI_Vault\experiments\M-772_measurements.json
```

The first pre-collection import-path failure and amendment are documented in `M-772_amendment01.json`; it launched zero helpers. The measured run, five per-call trace files, two timeout trace files, original and amended source freezes, runner, fixtures, and preregistration are retained. Never overwrite or rerun against these paths.

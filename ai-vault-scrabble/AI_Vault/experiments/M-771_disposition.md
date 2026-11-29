# M771 disposition: controlled process-census fixture

**Status:** census integrity passed; intended sub-10-ms mechanism remains untested. This is measurement-infrastructure evidence only.

## Result

The amended direct-process oracle completed all 450 launches: all 450 retained handles returned normal exit status, all direct `GetProcessTimes` records were present, case identities were unambiguous, and all 450 were observed by the 10-ms recursive `psutil` poll. No PID collision occurred. The source freeze matched all five frozen hashes. The three `NoSuchProcess` poll races occurred after child exit and did not prevent direct-handle identity accounting.

However, the prescribed target execution durations did not produce sub-10-ms process lifetimes. Windows launch/startup overhead dominated: actual lifetime min/median/max were 28.2/32.0/74.2 ms for target 1 ms, 32.5/36.3/69.8 ms for 5 ms, 36.4/41.5/67.4 ms for 10 ms, 52.2/55.7/105.0 ms for 25 ms, and 126.6/131.4/161.6 ms for 100 ms. Thus the machine-readable fixture label `FALSIFIES_SHORT_LIFETIME_MISS_FOR_FIXTURE` overstates what was manipulated. The broad hypothesis that a 10-ms poll can miss processes shorter than 10 ms is **not tested**; the valid observation is complete detection for these fixture processes, whose measured lifetimes were at least 28.2 ms.

Polling also undercounted direct-handle CPU: 80.6% pooled, with ratios 66.2%, 51.1%, 56.5%, 76.3%, and 92.7% across the five assigned target strata. This demonstrates that presence detection in this fixture does not validate poll-sampled CPU accounting. It does not establish the cause of M770's one-process discrepancy or quantify Macondo helper CPU bias.

The initial WMI/CIM event listener preflight was denied before any child launch. Amendment 01, recorded before fixture collection, replaced that oracle with exact `Popen` PIDs and retained handles. No M770 outcome data or Macondo seed was used; next official seed remains 20297304.

## Disposition and next experiment

Treat M771 as a successful direct-handle fixture and an inconclusive test of sub-10-ms detection. Do not repeat it unchanged. The measured CPU undercount and the inability to infer helper identities from process-tree snapshots motivate M772: opt-in telemetry at the existing `macondo_bot_play` launch boundary, where the exact helper process handle is already available. Validate traced/untraced output, return code, timeout and parsed-move parity on frozen helper fixtures. Then use direct helper CPU records in a fresh, independently frozen SIMMING confirmation; do not reuse M770 seeds. Keep the M752 package opt-in and the champion/defaults unchanged.

## Reproduction

From `mitsake/`:

```powershell
.\.venv\Scripts\python.exe scripts\m771_process_census.py --execute --out ..\ai-vault-scrabble\AI_Vault\experiments\M-771_measurements.json
```

Artifacts: `M-771_measurements.json`, `M-771_data/{spawn_manifest,child_results,poll_samples}.jsonl`, both source-freeze manifests, the preregistration, amendment 01, and the listener preflight folder. Do not rerun over these frozen outputs.

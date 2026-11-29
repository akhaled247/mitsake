# M771 preregistration: process-tree sampling coverage

**Status:** preregistered before implementation and data collection.  
**Primary family:** Runtime, correctness, and measurement infrastructure.  
**Family effect:** diagnostic only; does not advance/reset the substantive algorithm-family streak.  
**Purpose:** test the M770 helper-census failure mechanism. This is not Scrabble strength evidence and cannot identify the cause of M770's particular missing helper.

## Evidence motivating the experiment

M770's frozen collector sampled `psutil.Process.children(recursive=True)` every 10 ms, stored maximum CPU by PID, and classified helper processes by executable name. In seed cluster 20297298, the turn trace contained 23 Macondo helper calls but the sampler recorded only 22 unique helper PIDs. The confirmation stopped below its required sample size. It is unknown whether the collector missed a short-lived process, PID reuse collapsed two processes into one set member, a call did not launch the expected helper, or another protocol detail explains the mismatch.

Microsoft documents ETW process start/stop events with process and parent PIDs, and `GetProcessTimes` returns cumulative process user/kernel CPU time in 100 ns units. The proposed independent census will use the Windows `Win32_ProcessStartTrace` / `Win32_ProcessStopTrace` event stream; direct `CreateProcess` handles will provide a second exact process/CPU record for controlled fixture children. These records are independent of the 10 ms recursive `psutil` snapshot method.

Sources: [Microsoft ETW overview](https://learn.microsoft.com/en-us/windows-hardware/test/wpt/event-tracing-for-windows), [Win32_ProcessStartTrace](https://learn.microsoft.com/en-us/previous-versions/windows/desktop/krnlprov/win32-processstarttrace), [Win32_ProcessStopTrace](https://learn.microsoft.com/en-us/previous-versions/windows/desktop/krnlprov/win32-processstoptrace), and [GetProcessTimes](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-getprocesstimes). ETW/WMI event classes document identity and lifecycle, not per-process CPU; CPU ground truth in this experiment therefore comes from the retained native process handles.

## Hypothesis and alternatives

**H1:** the 10 ms recursive process-tree poller can miss real descendant processes when their lifetime is short relative to the sampling interval. The deficit should be concentrated among children with 1–10 ms target execution, while 100 ms children should be almost fully observed.

**Alternative explanation:** M770's traced Macondo calls may not map one-to-one to helper process launches, or another process-classification/protocol detail may explain its single-process discrepancy. The controlled fixture cannot settle that M770-specific question. It will report any natural PID collisions in its launch block, but will not force PID reuse.

**H2:** if the event census and direct process handles agree on all created children, and the legacy sampler sees the same count across every lifetime band, short lifetime does not explain M770. The original discrepancy then remains unresolved and must not be attributed to polling.

## Frozen treatment and fixture

Build a small Rust child executable that busy-waits for a requested duration after process start, then exits normally. A Python coordinator will launch children as descendants of one observed root while running the exact M770-style recursive `psutil` poll at 10 ms intervals. For every launch, retain the `Popen` process handle and expected PID. A separate PowerShell CIM event listener will record matching `Win32_ProcessStartTrace` and `Win32_ProcessStopTrace` events for the coordinator PID. After completion, query `GetProcessTimes` through each retained native handle.

Use five frozen target-runtime strata: 1, 5, 10, 25, and 100 ms. Run 30 children per stratum in each of three repetitions (450 children total). Randomize launch order and between-child phase delays with frozen Python seed `7712026`; do not retry an individual child. This schedule creates sub-sample, boundary, and comfortably-above-sample lifetimes. Measure actual start-to-exit wall duration and CPU from the retained process handles; target duration is the assigned stratum, not an assumption about achieved duration.

The legacy sampler will report both its M770-equivalent unique-PID count and a PID-plus-creation-time identity count. It will also preserve every successful child sample observation. The independent ETW/WMI start/stop log and exact spawn manifest will be matched by PID, parent PID, image name, and run identifier. The final measurement table is stratified by target duration and repetition. All raw source, binary, event, spawn, and sampling logs are retained.

## Outcomes and fixed decision criteria

Primary measure: fraction of exact spawned child processes observed by the 10 ms legacy poll, by target-runtime stratum. Report per-repeat counts and pooled proportions with Wilson 95% intervals; process observations within one burst are diagnostic and are not treated as independent competitive-game samples.

Secondary measures: event-census completeness versus exact spawn manifests; event start/stop pairing; number of PID reuse collisions; direct-handle CPU seconds versus summed maximum `psutil` CPU samples by stratum; actual child lifetime distributions; polling cost and collector runtime.

**Fixture integrity passes only if** all 450 child handles return normally, each spawn manifest has a unique launch row, the event listener reports no startup/shutdown error, and its start and stop events match all 450 process identities. A missed/extra event, event listener failure, or lost output makes the experiment infeasible; do not infer poller coverage from an incomplete oracle.

**Support H1** if poller coverage is below 99% in either 1, 5, or 10 ms stratum, is at least 99% in the 100 ms stratum, and the independent census agrees with the complete spawn manifests. **Falsify the predicted short-lifetime mechanism for this fixture** if coverage is 100% in each stratum and no identity collapse occurs. Other patterns are inconclusive and will be reported as observed. These are mechanism criteria, not a production patch or strength gate.

No threshold, stratum, seed, duration, or analysis method may be changed after inspecting the results. No M770 outcomes may be opened or analyzed. No Macondo seeds are reserved or used. No production defaults, champion, or M770 frozen files may be changed.

## Resource bound and reproduction

One serial run; maximum 450 children, 180 seconds wall, and 120 seconds summed child CPU. Abort and classify infeasible if the cap is exceeded, the ETW event provider is unavailable, or any fixture-integrity criterion fails. No retries or replacement runs. Keep M770 seed reservation/retirement intact; next fresh official seed remains 20297304.

After preregistration, freeze the scripts and Rust compiler/binary hashes before running:

```powershell
cd C:\GitHub\scrabble\mitsake
rustc --edition 2024 -C opt-level=3 scripts\m771_process_probe_child.rs -o ..\ai-vault-scrabble\AI_Vault\experiments\M-771_process_probe_child.exe
.\.venv\Scripts\python.exe scripts\m771_process_census.py --execute --out ..\ai-vault-scrabble\AI_Vault\experiments\M-771_measurements.json
```

The script must refuse to collect without explicit `--execute`, refuse to overwrite outputs, and verify the preregistered source freeze before spawning the first child.

## Amendment 01 — preflight-selected exact process oracle

**Recorded before launching any M771 child.** A listener-only preflight of the registered PowerShell `Win32_ProcessStartTrace` / `Win32_ProcessStopTrace` collector returned `Microsoft.Management.Infrastructure.CimException: Access denied` while registering the WMI/CIM indication query. No M771 child was launched and no process coverage observations were collected. The preflight artifacts are `M-771_listener_preflight/ready` and `status.json`. Do not retry this event-subscription path or treat its zero event counts as experiment data.

Replace the event-stream requirement with the direct `CreateProcess` oracle already described in the fixture: each successful Python `Popen` call records the returned PID and retains its process handle; `GetProcessTimes` on that same handle after exit supplies process creation/exit FILETIMEs and cumulative user/kernel CPU. The exact spawn manifest is therefore the created-process inventory, independent of recursive process-tree polling. Microsoft documents that `CreateProcess` returns both process handle and identifier, and that the handle remains valid after process termination until closed ([CreateProcessW](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-createprocessw), [process handles and identifiers](https://learn.microsoft.com/en-us/windows/desktop/procthread/process-handles-and-identifiers)). The registered `GetProcessTimes` source remains authoritative for the CPU fields.

The revised fixture-integrity gate requires 450 successful launches, 450 normal exits, successful direct-handle time queries for every case, a one-row-per-launch manifest, and no ambiguous PID/creation-time match. The runner will record direct-handle creation/exit times and match each poll observation by PID and creation time. Event-provider availability is no longer a gate. The strata, seed, budgets, sample counts, primary measure, confidence intervals, thresholds, and no-retry rule are unchanged. This amendment changes only the infeasible census instrument before data collection; no outcomes or M770 data informed the change.

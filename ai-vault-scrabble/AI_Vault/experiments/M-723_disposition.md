# M723 disposition: canonical-order all-legal screening

**Date:** 2026-11-17. **Primary family:** Search structure (consecutive streak 2). **Disposition:** STOP_AT_RUNTIME_GATE before target reservation. The action-support hypothesis remains untested.

## What completed

- The M723 parity helper separately checks Python/native legal-set equality, uniqueness/coverage of the Rust full-ranked list, and the Rust top-12 prefix. Its focused tests passed 4/4; the inherited M722 budget/schema tests passed 10/10. All new scripts compiled after correcting a source indentation error before runtime.
- The fixed seed-free full-path probe ran the canonical all-legal policy with the corrected 9,856-call workload under a parent process and the registered 180s/root limit.

## Runtime stop

The worker exceeded the 180-second root cap during `screen_actions`; it raised `TimeoutError` while evaluating the registered 9,856-call fixture workload. The parent terminated the worker and wrote `M-723_runtime_probe.json` with status `FAIL_STOP`, elapsed parent time 187.04s, peak RSS 11.3 MiB, and no persisted numeric values. The worker did not persist the fixture seed, per-action calls, partial values, or selected actions. Do not reconstruct them by rerunning the fixture.

This is a feasibility failure for the registered broad-screen workload, not evidence that broad screening is strategically good or bad. M723 Tier1/freeze and source reservation were not completed. No target games were collected and target frame 7230201-7230500 remains unreserved. Retire the fixed seed-free fixture pool 7230001-7230020 under its no-replacement rule; do not rerun or expand it. No Macondo seeds or strength evidence.

## Reproduction and limits

From `mitsake/`, the one-shot probe command was:

```powershell
.venv\Scripts\python.exe scripts\m723_runtime_probe.py
```

The captured worker exception shows the 180s timeout. Its numeric work was transient and not written to disk. The compact failure artifact's SHA is `f130458c23ee5e253fe3fd9bea0ac8964bf67281bd29626bcdbc7f38c9066ca0`. No defaults/champion/EX-182 changes.

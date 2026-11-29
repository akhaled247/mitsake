# M841 preregistration: hard parent deadline and durable child progress

**Date:** 2026-11-22. **Primary family:** runtime, correctness, and measurement infrastructure. **Stage:** synthetic process-control diagnostic. **No game, lexicon, seed, or external helper.**

## Hypothesis

A parent-owned process supervisor that polls a child independently of its synchronous work can enforce a hard wall deadline, persist flushed child output and lifecycle progress, terminate and reap a blocked child, and preserve stdout/stderr for diagnosis. This tests the failure mechanism observed in M839: its elapsed-time check was inside the child and could not preempt a long synchronous legal-move call.

## Frozen treatment and controls

Implement an opt-in research helper that launches one child with stdout and stderr redirected to durable files, records `START`, periodic `POLL`, and terminal `EXIT`/`TIMEOUT` lifecycle events as JSONL, and has the parent check `Popen.poll()` against a monotonic deadline. On timeout, terminate the child, wait with a short bound, then force-kill and wait again if necessary. Report exit code, timeout flag, wall time, and log paths.

Run two seed-free controls through the exact same supervisor:

1. **Fast child:** prints and flushes one stdout line and one stderr line, exits 0. Require both exact contents, terminal event, exit code 0, and no timeout.
2. **Blocked child:** writes and flushes a start marker, then sleeps for 10 seconds under a 250ms parent deadline. Require timeout classification, durable start marker, terminal `TIMEOUT` event, no live child after return, and total supervisor wall <=2 seconds.

The primary treatment metric is hard-deadline enforcement and process cleanup, not throughput. A child that continues after return, missing durable logs, false timeout classification, or >2s supervisor wall falsifies feasibility. Run the focused tests and one seed-free CLI control once; no dynamic thresholds.

## Resource and interpretation limits

The child is a direct Python process with no spawned descendants. Passing does not establish process-tree containment for arbitrary helpers or make the M839 Scrabble cohort valid. M839 seeds 8391001-8391010 remain retired. No production integration or game-data experiment follows automatically; only a new preregistered fixture attempt with a new frame may use the verified supervisor.

## Reproduction and artifacts

Implementation and focused test: `mitsake/scripts/m841_process_watchdog.py` and `mitsake/tests/test_m841_process_watchdog.py`. Run from `mitsake/`: `.venv/Scripts/python.exe -m pytest tests/test_m841_process_watchdog.py -q`; then freeze sources and run `.venv/Scripts/python.exe scripts/m841_process_watchdog.py --preflight` once. Store freeze, logs, results, manifest, and disposition under `ai-vault-scrabble/AI_Vault/experiments/`. No seed reservation, Macondo, NWL23, source code transfer, champion/default change, or strength claim.

**Amendment 01:** the registered timeout is 1.0s (not the initial 250ms) to allow the direct Python child to start and flush its marker on this Windows host. The total supervisor wall gate remains <=2s; see `M-841_preregistration_amendment01_startup_margin.md`.

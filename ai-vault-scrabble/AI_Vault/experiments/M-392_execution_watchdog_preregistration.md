# M-392 ? corrected process-isolated watchdog probe

## Purpose

M-391's synthetic kill/reap tests passed, but its actual-root probe failed because the parent passed a relative event path to a child running from `mitsake`. M-392 corrects that harness defect as a new preregistered run; it does not change the worker algorithm or infer from M-391 partial calls.

## Frozen procedure

Run the frozen M-391 worker, with the frozen M-390 protected computation, on eligible M-386 public roots 8?17. Pass absolute row, result, and event paths. Before counting a worker as complete, require an output file with exactly 3,264 calls (192 discovery and 3,072 holdout), a heartbeat log, and the expected root identity. Discard move values, choices, regrets, scores, and racks; retain only timing/call counts and artifact hashes.

Use a 120-second subprocess timeout per root, hard kill and reap within five seconds, and a 40-minute whole-probe cap. No retries. Acceptance requires at least 8/10 complete workers, correct artifacts/accounting, and all timed-out workers reaped. Any worker/path/provenance/call-count error invalidates the probe.

## Inputs and interpretation

Only the M-386 public trace, M-310 integrity audit, frozen worker/source, NWL23, and release extension are inputs. M-389/M-390 results and M-391 partial progress are not read. This is execution feasibility only; it cannot validate the protected-incumbent algorithm or playing strength. A new preregistration is required before any method comparison.

## Freeze

Freeze the M-392 parent/tests, M-391 worker, M-390 algorithm, candidate helper, native code/extension, trace/audit hashes, and this protocol before evaluator calls.

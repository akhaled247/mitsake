---
title: M-960 interrupted incomplete closeout
audience: agent
agent_load: default
date: 2026-12-10
---

# M-960 — interrupted / incomplete (no performance verdict)

Closed as **INTERRUPTED_INCOMPLETE**. Diagnostic only. **No throughput, wall, CPU, speedup, or integrity verdict.** Do not analyze, retune from, or resume this partial stream.

## Known evidence (counts and paths only)

| Item | Recorded fact |
| --- | --- |
| Command session | **65587** identity **unknown** in this recovery (not reattached) |
| Python worker | **gone**; CIM query found **no** process whose command line matched `m960` and **no** live PID **20532** |
| Cause / exit status | **unknown** (no terminal JSON, no captured rc) |
| Result JSON | **absent** (`2026-12-10-m752-16vs4-broader-cohort-profile.json` does not exist) |
| JSONL path | `ai-vault-scrabble/AI_Vault/session_checkpoints/2026-12-10-m752-16vs4-broader-cohort-profile.jsonl` |
| JSONL bytes | **31117** |
| JSONL SHA-256 | `e4caaa0018fe99ebbda3bfff52cc466619894aed0e4ad4cd0ef8f515321d9388` |
| JSONL rows | **55** total: **2** `warmup=true`, **53** `warmup=false`; all `experiment_id=M-960` |
| Complete timed calls | **53 / 200**; incomplete |

Frozen and **byte-for-byte preserved** (not rewritten this closeout): M-960 prereg, runner, focused tests, and the raw JSONL above.

## What this closeout does not do

- No timing numbers, medians, geomeans, CIs, or action/work inferences from the partial cohort.
- No `--execute` resume of M-960.
- No overwrite of the JSONL.
- No official seed, Macondo, `benchmark.py`, engine, default, or registry change.

Recovery is separately preregistered as **M-961** (`session_checkpoints/2026-12-10-m961-m752-16vs4-clone-memo-preregistration.md`). Seed **20299175** unused.

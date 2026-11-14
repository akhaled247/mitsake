---
title: M-321 seeded Macondo helper multi-seed repeatability results
agent_load: optional
---

# M-321: Seeded Macondo helper multi-seed repeatability

**Result: failed.** Of 20 distinct seeds repeated five times on the same opening CGP, only 13 mapped to one action. Seven seeds produced multiple actions; seed index 1 reproduced the earlier mismatch. No helper calls failed, and the run completed in the five-minute bound.

| Seed | Actions across five repeats |
| ---: | --- |
| 1 | `8G QI` x2, `8H QI` x3 |
| 7 | `(exch JQ)` x1, `8G QI` x4 |
| 8 | `(exch IJNQ)` x2, `(exch JQ)` x3 |
| 14 | `8H QIS` x3, `8G QIS` x2 |
| 15 | `8H QI` x1, `8H JIN` x4 |
| 17 | `8G QI` x4, `8H QI` x1 |
| 19 | `8H QIS` x4, `8H QI` x1 |

The remaining 13 seeds returned one action in all five repetitions. Unstable calls completed in roughly 1.14-1.26 seconds, so the variation occurred at similar wall times. Full outputs, call timings, and hashes are in [the JSON artifact](M-321_seeded_repeatability_diagnostic.json). Reproduce from repository root:

```powershell
$env:VIRTUAL_ENV = (Resolve-Path ai-vault-scrabble/.venv).Path
$env:PYTHONPATH = (Resolve-Path mitsake).Path
ai-vault-scrabble/.venv/Scripts/python.exe mitsake/scripts/m321_seeded_repeatability.py --json-out ai-vault-scrabble/AI_Vault/experiments/M-321_seeded_repeatability_diagnostic.json
```

## Interpretation

The global `frand` and bag/Simmer streams are seedable, but the seed-to-action mapping is not robust across fresh processes. A likely remaining cause is time-limited, multithreaded `Stop99` simulation: `eliteBestPlay` sets the adaptive stop condition and calls `Simulate(ctx)` under a wall-clock deadline. Thread scheduling may change the completed simulation set or the order in which evidence reaches the stopper. This is source-supported but not yet isolated. Do not use the alternate helper for deterministic replay, CRN, or strength panels.

M-322 preregisters `SimThreads=1` on the same seeds and snapshot to isolate schedule sensitivity. Even a repeatability pass would not establish policy parity or qualify the alternate helper for a strength panel.

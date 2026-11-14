# M446: Independent rack-mobility source confirmation

## Hypothesis

M445's five-seed feasibility screen found more high-branch exact-endgame game groups under count-only rack-mobility self-play than under greedy-score or static-equity controls. Test whether the signal replicates on 30 fresh paired seeds.

## Frozen policies and source metric

Use the unchanged M445 definitions: greedy and static-equity controls; mobility selects from the equity/score-union candidate slate (`candidates=12`) by exact native legal-move count on the resulting board and leave rack, with static equity, score, and stable move key as tie breaks. Each policy plays both seats. Public qualifying group: at least one turn with empty bag, combined rack size at most six, and candidate slate size at least 16.

## Design and confirmation gate

- Seeds `20267535-20267564`, paired across all three policies; M445 discovery seeds and M437 invalid-launch seeds are excluded.
- Training/source-feasibility telemetry only. Record only per-game public counts and batch manifests. Do not inspect actions, move values, score outcomes, validation/test data, or M431 estimates.
- Primary comparisons: paired exact one-sided McNemar tests for mobility versus greedy and mobility versus equity, with Holm adjustment across two tests at familywise alpha 0.05.
- Confirm the source only if mobility qualifies at least 12/30 groups and both Holm-adjusted p-values are at most 0.05. These are the M439 criteria unchanged.
- Hard cap 900 seconds per policy, 2,700 seconds whole-run process tree; no retries or seed replacement. Any failure retires the entire seed block.
- A positive result validates only this source-generation mechanism. It does not validate move quality, playing strength, or M431. A negative result retires this exact mechanism; a runtime failure is classified separately.

## Reproduction

Freeze all M446 collector, audit, supervisor, preregistration, seed ledger, Python/Rust runtime, and lexicon inputs. Then run:

```powershell
cd C:\GitHub\scrabble
mitsake\.venv\Scripts\python.exe mitsake\scripts\m446_generator_supervisor.py --preflight
mitsake\.venv\Scripts\python.exe mitsake\scripts\m446_generator_supervisor.py
mitsake\.venv\Scripts\python.exe mitsake\scripts\m446_generator_public_audit.py
```

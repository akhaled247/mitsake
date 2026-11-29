---
title: EX-285 disposition
agent_load: default
---

# EX-285 disposition — adaptive wide-root feasibility signal

Status: **complete local policy-reference screen; registered advancement gates failed**. The treatment did not complete its scheduled root work under the shared 6-second cap, and process CPU was not matched. No strength claim or production change.

## Correctness and work accounting

The seedless preflight passed. Rust schedule tests passed for all candidate counts 2-64 at 8 trials/root; the existing 12x8 schedule remained `[2,4,8,12]`. The synthetic Tier-1 fixture exposed 31 roots at requested width 24, reported all 31 unique roots, returned a legal move, and accounted for 110 attempted slots before its 6-second cap against 248 scheduled slots. No experimental labels or Macondo calls were used for the fixture.

The fresh screen captured 20 legal states from 10 local game clusters (10 early and 10 late). Expected root work matched exactly: 5,376 slots per arm (treatment/control 1.000). Candidate support and visit vectors matched every state; the treatment retained all 27-44 roots.

Actual work diverged under the 6-second depth-2 cap. Control executed 5,376 slots (3,014 full depth-2, 2,362 depth-1 fallbacks). Treatment executed 3,562 slots (3,192 full depth-2, 370 fallbacks), because it stopped between halving stages after cap hits. This is 66.3% of the treatment's scheduled slots. Cap hits were 16/20 control and 17/20 treatment. Thus the pre-search expected-root-work gate passed, but realized work did not match.

## Outcomes and compute

Control agreed with Macondo on 9/20 states (45%); treatment agreed on 10/20 (50%). Paired difference was +1/20 (+5 percentage points), with the frozen cluster-bootstrap 95% interval **[0,+15] points**. The interval lower endpoint was not above zero and the gain was below the registered +3-state criterion. The Macondo reference action was in 17/20 supports for both arms.

Mitsake CPU was 231.20 seconds control and 135.25 seconds treatment (ratio **0.585**); wall was 238.22 versus 139.29 seconds (ratio **0.585**). The treatment CPU gate `[0.95,1.05]` failed. It used substantially less CPU while completing 178 more full depth-2 trials and 1,992 fewer fallback trials, but also completed 1,814 fewer total root slots. These are diagnostic observations, not matched-compute strength or efficiency evidence.

## Conclusion and continuation

The full-support adaptive allocator passed schedule correctness and exposed a consequential cap interaction: uniform control spends substantial time finishing allocated fallback trials, while halving exits between stages. The screen cannot determine the playing-strength effect at equal realized compute. Do not tune or rerun on these states.

Retire local labels **2850101-2850110**. No official match seeds, cloud transfer, champion/default changes, or competitive claim. A separate fresh test may give the adaptive arm a longer per-decision cap so it can finish the same registered root-slot budget, then require actual CPU matching before interpreting agreement. The 12-second cap proposal is a new preregistered treatment choice, not a change to EX-285.

Artifacts: `EX-285_wide_root_paired_halving_preregistration.md`, `EX-285_data/tier1_fixture.json`, and the frozen rows/results/source/manifest under `EX-285_data/`.

Reproduction from `mitsake/`:

```powershell
& '.venv/Scripts/python.exe' scripts/ex285_wide_root_paired_halving.py --preflight
& '.venv/Scripts/python.exe' scripts/ex285_wide_root_paired_halving.py --fixture-check
& '.venv/Scripts/python.exe' scripts/ex285_wide_root_paired_halving.py --execute
```

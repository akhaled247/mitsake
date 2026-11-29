---
title: EX-286 disposition
agent_load: default
---

# EX-286 disposition — completed-work adaptive allocation screen

Status: **complete local policy-reference screen; advancement gates failed**. The experiment completed with integrity, but actual root work was materially below the frozen treatment budget. The CPU gate passed; the completed-work gate and action-agreement advancement criteria did not. No strength claim, promotion, or default change.

## Integrity and work

The seedless preflight and synthetic fixture passed before labels were invoked. The frozen input and post-run artifact manifests both verify with no hash or byte-count mismatches. The one-shot run completed all 20 legal/invariant-valid states across 10 clusters (10 early, 10 late), with no partial rows. Macondo reference traces exist for all 20 states. Treatment retained 28–45 unique roots per state (control 13–23); all reported treatment root visits were positive.

The pre-decision expected root-work ratio was 0.9761 and passed `[0.95,1.05]`. Realized completed root trials were 4,690 treatment versus 5,696 control, ratio **0.8234**, failing the same frozen interval. This is the decisive work-accounting failure. Mitsake process CPU was 178.52s treatment versus 180.50s control, ratio **0.9890**, and passed the CPU gate; wall was 183.75s versus 186.02s. The capped treatment completed 4,492 full depth-2 trials and 198 depth-1 fallbacks; control completed 3,625 full and 2,071 fallback trials. Thus CPU matching did not imply equal completed root work: the allocator spent more of its available compute on full-depth evaluations, while completing fewer total root trials. This may explain the observed policy-choice movement, but it does not satisfy the registered equal-work comparison.

## Policy-reference outcomes

Treatment agreed with pinned Macondo v0.13.9 SIMMING_BOT on **7/20** states, versus **5/20** for control, paired difference **+2/20 (+10 points)**. The frozen 10,000-resample cluster-bootstrap 95% interval was **[0,+25] points**. Both required advancement conditions failed: difference was below +3 states, and the interval lower endpoint was not above zero. Macondo's selected action was supported by the generated root set on 16/20 treatment states and 14/20 control states; this is support coverage, not a correctness oracle. The result is descriptive only because realized work failed its gate, and the cohort is too small for a strength claim.

## Conclusion and follow-up

The 12-second treatment cap matched process CPU but did not finish the registered root-work budget. EX-285's cap interaction was therefore only partly addressed: the added time improved treatment's share of full-depth trials, but did not restore equal completed work. The agreement point estimate is favorable but inconclusive and cannot be used to advance the allocator. Do not tune or rerun on these states.

Retire all local labels **2860101–2860110**. No official match seed, cloud transfer, full competitive panel, champion/default change, or promotion occurred. The current owner routing in `AGENT_CURRENT.md` stops the discovery branch and returns work to pinned Macondo/Quackle/MAGPIE integration efficiency. Do not start an EX-287 or other new discovery screen under this route. Full competitive testing remains blocked by the M796 host interruption and unresolved M815 NWL23 processing rights.

Artifacts: `EX-286_wide_root_halving_completed_work_preregistration.md` and `EX-286_data/` (including source freeze, positions, root counts, Tier-1 fixture, progress log, Macondo traces, results, and artifact manifest).

Reproduction (the consumed one-shot command must not be rerun):

```powershell
& '.venv/Scripts/python.exe' scripts/ex286_wide_root_halving_completed_work.py --preflight
& '.venv/Scripts/python.exe' scripts/ex286_wide_root_halving_completed_work.py --fixture-check
& '.venv/Scripts/python.exe' scripts/ex286_wide_root_halving_completed_work.py --execute
```


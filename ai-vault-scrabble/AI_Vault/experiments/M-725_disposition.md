# M725 disposition: prequential profile posterior

**Date:** 2026-11-17. **Primary family:** Data/opponent characterization (streak 1). **Disposition:** STOP_AT_PRE_SCORE_SUPPORT_GATE. The posterior-prediction hypothesis remains untested; this is not evidence against its predictive value.

## Integrity and runtime

- Pure helper/scorer tests passed 9/9; pre-data Tier1 passed. The frozen M704 model checksum is `044768d7ed00559e5ec48f5e2d2fb154641d5133fe843e6383f623f53db14177`.
- The two-profile fixture runtime probe passed in 71.41 seconds, replaying 12 HASTY and 11 SIMMING actions with no SearchAgent-rack leaks. Fixture seeds 7250001-7250002 are retired; their numeric likelihoods were not persisted.
- The 27-file implementation freeze passed. The 40 target seeds were reserved only after Tier1/runtime/freeze and collected once: 20 complete HASTY games (20296718-20296737) and 20 complete SIMMING games (20296738-20296757). Total collection wall time was 1,050.58 seconds, below the 7,200-second cap.
- Independent outcome-blind audit passed: exact profile/version/NWL23 identity, all seeds and terminal games, no truncations, all panel/turn/normalized-stream hashes verified. M632 legal replay verified 242 HASTY and 240 SIMMING play actions; SearchAgent rack leak count was zero. See `M-725_collection_integrity_audit.json`.

## Support stop

The registered support floor required at least 8 eligible high-bag actions in at least 15 games/profile and at least 200 eligible actions/profile. The verified support audit found:

- HASTY: 138 eligible actions total; only 3/20 games had at least 8.
- SIMMING: 144 total; only 8/20 games had at least 8.

`m725_score.py` wrote `M-725_support_audit.json` and stopped before computing any M704 profile likelihoods. No action likelihood, posterior comparison, bootstrap, outcome analysis, or strength result exists; `M-725_analysis.json` was not created. The support failure is a preregistered feasibility stop, not a predictive falsification. Retire all 40 seeds and do not replace, extend, or reopen them.

## Reproduction and limits

From `mitsake/`:

```powershell
.venv\Scripts\python.exe scripts\m725_runtime_probe.py
.venv\Scripts\python.exe scripts\m725_freeze.py
.venv\Scripts\python.exe scripts\m725_reserve_seeds.py
.venv\Scripts\python.exe scripts\m725_collect.py
.venv\Scripts\python.exe scripts\m725_integrity_audit.py
.venv\Scripts\python.exe scripts\m725_score.py
```

The score command exits successfully with status `FAIL_SUPPORT_STOP`; it creates no profile-likelihood results. Source model, production defaults, champion, and EX-182 are unchanged. M725 offers no strength or promotion evidence.

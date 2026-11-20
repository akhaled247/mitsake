# Continuation checkpoint: M748/M749 disposed, M750 selected

**Date:** 2026-11-20. Active objective remains improving Mitsake general playing strength; no production promotion occurred.

## Verified current state

- Champion: `champion-guarded-legacy-depth1`; production defaults, EX-182, benchmark definitions, and ladder state unchanged.
- M748 one-root local NWL23 diagnostic: root seed 7480001, ply 8, 94 legal moves. Pilot/depth-2 Spearman mean 0.2608, top-3 recall 0.2708; both width-12 supports contained the same actions, both chose action 0, and both had zero descriptive regret on 128 independent worlds. Batch/scalar parity error 0.0; 25.94s and 402,227,200B peak working set. Registered durable pre-deep snapshot was not persisted before deep evaluation; disposition is exploratory with protocol deviation. Root/worlds retired; never rerun.
- M749 paired sequential halving: 240 frozen synthetic cases, 192 evaluations per arm. Correlated delta -0.013109 (95% [-0.025728,-0.002047]); heteroscedastic -0.039424 ([-0.095915,-0.001746]); both miss the -0.05 practical gate. Rare-catastrophe delta -0.031017 ([-0.100761,+0.056048]), no harm gate. Integrity passed; suite 0.090s, max observed RSS 44,806,144B. Retire all cases; do not retune/re-run. No Scrabble inference.
- M743 calibrated-win-probability hypothesis remains untested: collector failed before analysis on the 55th game with Windows status 0xC0000142; one later valid single-call smoke succeeded. Its partial trace and seeds 20297080-20297179 are retired. Next fresh Macondo seed remains 20297180.

## M748 artifacts

- `experiments/M-748_disposition.md`
- `experiments/M-748_tier2_results.json`
- `experiments/M-748_postrun_integrity_audit.json`
- `experiments/M-748_implementation_freeze_v3.json` (executed); earlier freezes superseded

## M749 artifacts

- `experiments/M-749_disposition.md`
- `experiments/M-749_tier1_results.json`
- `experiments/M-749_postrun_integrity_audit.json`
- `experiments/M-749_implementation_freeze.json`
- Reproduction command (suite consumed; do not rerun): from `mitsake/`, `.venv/Scripts/python.exe -m scripts.m749_run_suite`

## Active route M750

Three-family slate selected **Evaluation, utility, and learned value/policy models**: fresh calibrated win-probability utility, starting with a seed-free per-cluster collector-orchestration smoke. See `experiments/M-750_post_disposition_three-family_slate.md`. Next actions: audit the frozen M743 collection/seed authority and available Macondo helper process interface; define a seed-free fixture testing per-cluster subprocess isolation, atomic cluster output, schema/hash integrity, and failure accounting; preregister before implementation/data. Do not reserve new game-label seeds until this feasibility gate and its source freeze pass. Do not reuse M743's partial trace or any M748/M749 fixture data as labels or roots.

## Current policy

Primary family streak: Evaluation=1. Next experiment must be selected from a new slate under `docs/spec/RESEARCH-DIVERSITY-POLICY.md`. No subagents, commits, pushes, or production changes.

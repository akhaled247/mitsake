# M732 terminal disposition and M733 route

**Date:** 2026-11-19. **Status:** M732 INCOMPLETE; no strength inference.

## Verified M732 state

- Collection terminal manifest records failure at `macondo-simming/shared-t4` after 3,780.70s of the 7,200s cap. Five arms completed; remaining two did not run. No Macondo workers remain.
- All target seeds HASTY 20296878-20296907 and SIMMING 20296908-20296937 are retired. The 20 local Tier2 seeds 7320001-7320020 are also retired. Next fresh Macondo seed: 20296938.
- Completed panel files and failed-arm diagnostics are preserved. No game scores/spreads or contrasts have been inspected or analyzed. Do not run either M732 analyzer.
- Pinned source audit at official Macondo v0.13.9 commit `8a2a24b89445e52162b37ff850e2c1f944fca797`: `Solver.Solve` suppresses context timeout/cancel errors and can return empty `bestSeq`; `endGameBest` unconditionally reads `seq[0]`. This verifies the failure path, not the exact trigger position. GPL-3.0 source inspected; nothing copied.
- Champion/default/EX-182 unchanged.

## M733 preregistered hypothesis and next action

M733 tests whether a cheap 8-common-world disagreement screen can identify reachable legal roots where the frozen top-equity candidate has higher independent 256-world simple regret. Preregistered target: 20 top-disagreement roots versus 20 disjoint random roots from a fresh 60-root cohort; +0.50 mean regret enrichment and bootstrap lower endpoint above zero. The finite depth-2 reference is diagnostic only.

M733 helper implementation and focused tests passed 7/7; py_compile passed. The artifact-writing Tier2 fixture on fresh seed 7330002 passed: 12 legal candidates, 96 pilot and 3,072 holdout calls, 47.370s. Seed 7330001 had no durable terminal output and is retired without inference. Retire both fixture seeds. Source seeds 7330201-7330600 remain uninvoked. Next implement the full collector/worker/analyzer and precollection freeze; no source seed until all Tier1 and runtime gates pass. Do not reuse M713/M377/M682 data, M732 outcomes, or any prior heldout roots/values.

## Archive

- M732 terminal manifest: `experiments/M-732_collection_manifest.json`
- Event journal: `experiments/M-732_collection_events.jsonl`
- Seed retirement digest: `experiments/M-732_seed_retirement.json` (SHA-256 `1f0ae1dae2e8eec46b29da35028d295e0b723d416a84433cdec4cbd1dc9c0da7`)
- Source diagnosis: `experiments/M-732_external_research_audit.md`
- Three-family slate: `experiments/M-732_post_disposition_three_family_slate.md`
- M733 preregistration: `experiments/M-733_disagreement_directed_position_discovery_preregistration.md`

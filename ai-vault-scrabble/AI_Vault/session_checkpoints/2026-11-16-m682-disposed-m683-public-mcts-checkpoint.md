# Continuation checkpoint: M682 disposed; M683 selected

**Date:** 2026-11-16. Continue the active Mitsake research goal; do not treat this checkpoint as mission completion.

## Verified champion and baseline

- Authoritative current plan still identifies guarded legacy Rust depth-1 as the global champion/default; M595/M598 packages remain unpromoted. `CHAMPION_REGISTRY.md` is an older snapshot, so use the current `tasks/plan.md` checkpoint plus unchanged champion/default configuration, not the stale registry timestamp.
- EX-182 remains the competitive promotion court. No M682/M683 result changes any production default, champion, ladder status, or EX-182 criterion.
- M682 and M683 are local decision-quality research only. Next fresh Macondo seed remains **20296418**.

## M682 state and artifacts

- Preregistered compute-allocation comparison: fixed-budget LUCB-style root allocation vs equal allocation; eight frozen actions; exact one-response oracle. Tier 1 passed: `mitsake/.venv/Scripts/python.exe -m pytest tests/test_m682_bai.py -q` (5 passed), 5,000 synthetic interval-coverage audit (100% joint coverage), and 5,000-scenario physical assignment/common-scenario audit.
- Frozen source/native/NWL23/leave-table implementation: `experiments/M-682_implementation_freeze.json`, embedded SHA-256 `59c77e3b1c755b84a2f76c596a8024be9cb0aed9ac9f3328ffe0091fc9606266`; file SHA-256 `7c5bf4e5bbddebb92dc20dd1cab2115740a27e5274306f5eaebb85b34b77ea2f`.
- Local cohort seeds 6820201-6820240 were collected once; 39 eligible roots (19 development, 20 heldout). First 12 roots per split and top-eight actions were frozen. Heldout values were never computed/opened.
- Development attempted five selected roots: two completed exact values and all 20 repetitions; three exact-oracle calls hit the 60s cap; seven roots remained. Maximum possible 9/12 < required 10/12; stopped at futility without regret statistics. M682 is disposed as feasibility failure; allocator quality is unadjudicated. Retire all 40 local seeds.
- Full detail: `experiments/M-682_disposition.md`, `M-682_disposition.json`, `M-682_post_disposition_research_slate.md`, and this directory's M682 artifacts. The pre-continuation partial is preserved at `M-682_development_interrupted_results.json`; final partial results hash is `56ce96af87d800217faa04f29680dde6b812af7d900e5cfb931cf2d8bfbfef3e`.
- M682 exposed exact-oracle wall-cap overruns. The branch-level deadline is cooperative and cannot preempt an expensive response call. Future evaluators need a frozen parent-enforced process deadline and progress persistence. Do not reuse M682 data/seeds or resume the allocator on this cohort.

## Active research routing

- Diversity state: M681 Search streak 1 -> M682 Compute allocation streak 1. No family streak reaches 2. The required post-disposition three-family slate is filed; it selected **M683 Search structure: public-observation MCTS**.
- M683 hypothesis: share root/action statistics across hidden tile worlds at identical public observations; branch only on observations the player can actually see. Compare sampled information-set search with independent determinization on fresh states, against an exact tiny-world oracle and at equal compute.
- External source notes are in the M682 slate: POMCP uses belief-state Monte Carlo plus MCTS and a black-box simulator; BAI-MCTS combines root best-arm selection with confidence-guided deeper sampling; OpenSpiel marks its IS-MCTS implementation lightly tested; Macondo documents GADDAG, shallow endgame search, and context-based cancellation. Sources: https://proceedings.neurips.cc/paper_files/paper/2010/hash/edfbe1afcf9246bb0d40eb4d8027d90f-Abstract.html ; https://papers.neurips.cc/paper/7075-monte-carlo-tree-search-by-best-arm-identification.pdf ; https://openspiel.readthedocs.io/en/latest/algorithms.html ; https://domino14.github.io/macondo/howitworks.html.
- No M683 preregistration, code, data, or seed reservation exists yet. First inspect the exact observation-consistent M675 functions and source constraints, then write M683 preregistration. Implement only Tier 1 key/transition and deadline tests; freeze implementation before reserving fresh local seeds. Do not change the chosen hypothesis based on M682 allocator outcomes.

## Exact next actions

1. Read `docs/spec/RESEARCH-DIVERSITY-POLICY.md`, this checkpoint, M682 disposition/slate, M675 disposition, `CONSTRAINTS.md`, and current `tasks/plan.md` before continuing.
2. Create a prospective M683 preregistration under `ai-vault-scrabble/AI_Vault/experiments/`, including the public information-state key, sampling/control algorithm, tiny-state oracle, runtime/process deadline, fresh split, and falsification/feasibility rules.
3. Build the minimal shared-information-node MCTS prototype and independent tiny-world tests. Check that the key excludes hidden opponent rack/bag order but includes board, scores, turn, own rack, bag count, scoreless count, and public history. Verify equal observations merge and distinct observations split.
4. Add a parent-enforced killable worker with per-root checkpointing before any candidate evaluation. Test hard timeout and cleanup on a deliberately non-yielding worker.
5. Freeze the implementation/native/lexicon inputs and test artifacts. Only then reserve fresh local M683 seeds; do not use 682 roots or Macondo seeds before the local feasibility gate.

## Known failures not to repeat unchanged

- M681 exact exhaustive public-root search: all ten selected development trees hit the 60s wall cap; strategic hypothesis unadjudicated.
- M682 exact one-response oracle: three of five attempted roots hit the 60s cap; no allocator cohort statistic; heldout unopened.
- Do not replace exact values with sampled values, select easier roots after inspecting treatment outcomes, increase caps, or reuse heldout/failed cohort data.

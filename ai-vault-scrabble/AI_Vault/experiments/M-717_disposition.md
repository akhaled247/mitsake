# M717 disposition: data-poor Box Thirding

**Date:** 2026-11-17. **Primary family:** Compute allocation, sampling, and metareasoning (streak 1 after M716 Evaluation). **Status:** inconclusive; no advancement.

## Result

The primary contrast, B3 regret minus equal-call equity-top-32 independent-uniform regret, was **+4.270 points/root**, with a 95% root-bootstrap interval **[-1.059,+10.694]** over 20 roots. The registered advancement threshold (mean <= -0.5 and upper endpoint <0) failed. The evidence-against criterion (lower endpoint >0) also failed. The result is inconclusive; the point estimate is unfavorable to B3 but not statistically decisive.

The paired-world uniform secondary contrast was +3.629 points/root (95% bootstrap [-1.015,+8.401]). Mean simple regret was 16.022 for B3, 11.751 for independent uniform over the 32 highest-equity actions, 12.393 for paired uniform over those actions, and 1.884 for static equity-top-1. Reference-oracle match rates were 5%, 10%, 10%, and 55%. B3 sampled a mean of 20 unique actions and spent 12 calls on repeat samples. Runtime p95 was 58.49 seconds/root. All methods were measured on the same frozen 64-action support and independent reference.

## Integrity and execution

- Implementation freeze: `5433d728437e5d920749345d910584f72ac8c9f4ab80d0e01bb7a421813c2e41`, 29 frozen inputs including the M717 preregistration, B3 implementation/tests, scripts, NWL23 lexicon, and loaded native binary.
- Seed-free Tier1 passed the B3 box-role/budget fixture, native/Python top-64 ordering and legality on a root with 380 legal actions, physical tile sampling, native fixed-world repeatability, board immutability, and seed validation. Five focused tests passed.
- Full seed-free root workload used exactly 2,144 native calls in 68.72 seconds on an 857-legal-action fixture, under the 180-second cap.
- Fresh cohort: 20 completed Random-vs-Greedy games, one eligible root/game, seeds 7170201-7170220; cohort SHA-256 `67c16fb4da8d0d6f4351f2b67f91238633e67c5284a5bd7488e59e198c7be237`. Legal counts ranged 104-13,398. Cohort checksum, freeze linkage, unique source seeds, eligibility, and terminal-game checks passed before scoring.
- All roots completed 32 B3 calls, 32 independent-uniform calls, 32 paired-uniform calls, and 2,048 independent reference calls. Total target runtime was 974.45 seconds; result SHA-256 `e8f327ceb8b7551efc3776f5c039a1da8819fcb6c396b4687334d529b7b08c23`. Analysis integrity passed; analysis SHA-256 `1d1b1908e7d8852fbb804f7b815b326952c690be810345d667fa6971cf172bbe`.
- Reproduction commands: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m717_collect_states.py`, then `mitsake/.venv/Scripts/python.exe mitsake/scripts/m717_run.py`, then `mitsake/.venv/Scripts/python.exe mitsake/scripts/m717_analyze.py`. The one-shot artifacts exist; do not rerun or overwrite them.

## Interpretation and failure analysis

The experiment falsifies the preregistered improvement prediction at the observed point estimate, but not at its statistical evidence-against threshold. The independent-uniform control evaluates a heuristic-ranked subset of 32; B3 spends only about 20 of its 32 calls on distinct actions and introduces actions without using their equity order. Static equity-top-1 performed best against this local reference. This suggests the tested B3 mechanism discarded useful ranking information and traded too much candidate coverage for repeat evaluation in this support/budget regime. It does not show B3 is generally weak, nor that its independent-arm theorem applies to this Scrabble return process.

Do not retune arm ordering, budget, r0, support size, or reference count on M717 roots. The finding is local to top-64 `equity_score_union` actions, 32 discovery calls, and the frozen depth-2 evaluator. It establishes no Macondo strength or competitive improvement. Retire all M717 local seeds 7170201-7170500: 7170201-7170220 were used; 7170221-7170500 were unused. No default, champion, or EX-182 change.

## Continuation

Use the fresh three-family slate `M-717_post_disposition_three_family_slate.md`. Compute-allocation family streak is 1. The next research hypothesis must be preregistered before any implementation that consumes evaluation data or any new seed. Preserve B3 as a tested negative/inconclusive stepping stone; its 20-unique/12-repeat allocation pattern may be useful when designing a prior-preserving or information-directed challenger, but that would require a new ID, mechanism, fresh roots, and a new primary family.

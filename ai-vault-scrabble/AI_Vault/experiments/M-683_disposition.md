# M683 disposition: cohort feasibility failure

**Date:** 2026-11-16  
**Primary family:** Search structure (streak 1)  
**Hypothesis status:** Unadjudicated; no algorithm-value evaluation occurred.

## Outcome

M683 Tier 1 passed: 10 focused tests, independent exact-oracle parity on the tiny fixture, public-value bound check, and parent-enforced worker cleanup. The timing-only fixture completed 512 simulations per arm in 5.44s and 5.39s. The preregistered source/native/data freeze was written before reserving the local cohort.

The one-shot label-blind collection consumed all 40 seeds, 6830201-6830240, but found only two eligible games: development seed 6830212 at turn 40 (bag 1, 13 legal plays) and heldout seed 6830237 at turn 36 (bag 1, 32 legal plays). The registered requirement was ten eligible roots per split. The cohort freezer stopped before freezing memberships or candidate actions: it reported `cohort-infeasible: only 1 eligible development roots`. No exact root values, MCTS rewards, or action selections were evaluated. Heldout data contains only one public root and no hidden rack/bag order; it was not opened for algorithm evaluation.

Retire the complete local seed block. Do not replace roots, widen eligibility, or reuse the two observed roots in this experiment. This is a cohort-generation feasibility failure, not evidence for or against public-observation MCTS.

## Artifacts and provenance

- Preregistration: `M-683_public_observation_mcts_preregistration.md`
- Implementation freeze: `M-683_implementation_freeze.json`, SHA-256 `b73881a0f72b43cdf92a76f719ffe83970d7848e12925892156b2af5905cdf52`
- Public cohort: `M-683_public_cohort.json`, SHA-256 `b3a6831e51baf59d5c6a3d099eb2f64bcddab37ab710a6cf7f6485477610a7b3`
- Cohort checksum embedded in the artifact: `0c1dee7af80706b26d335843f5d3d0888219a2aaacbd637c21f3ba0aa63d6068`
- Source seeds used and retired: 6830201-6830240. Fixture seed 6830001 and agent seeds 6830021-6830022 remain separately retired as Tier 1 only.
- No Macondo seeds, hidden rack labels, heldout values, production changes, or champion changes.

## Interpretation and continuation

The local random-game collector rarely reaches a nonterminal bag-1-to-3 state with a full acting rack and 4-40 legal plays. Two eligible games in 40 are far below the frozen 20-root target. The timing pilot therefore did not expose exact-oracle feasibility; it only established rollout throughput on an unrelated 227-play fixture.

Next run a fresh, preregistered cohort-generation feasibility study before spending another MCTS evaluation cohort. Compare independent generation mechanisms that preserve legal NWL23 states: ordinary RandomAgent self-play versus a state-directed legal policy that avoids ending the game while the bag is nearly empty. Use fresh seeds, persist public states only, and measure eligibility rate by split and resulting board/action descriptors. Do not carry forward the two M683 roots. If a generator reaches the cohort floor, freeze it and independently test exact-oracle feasibility before registering another algorithm-value run. Preserve the Search-family MCTS implementation as an untested candidate; do not tune its behavior from these results.

## Reproduction

The one-shot collector was run with:

```powershell
cd C:\GitHub\scrabble\mitsake
.\.venv\Scripts\python.exe scripts\m683_collect.py
```

The subsequent frozen cohort selection check was:

```powershell
.\.venv\Scripts\python.exe scripts\m683_freeze_cohort.py
```

The second command exited before producing a cohort freeze because only one eligible development root existed. Do not rerun collection or use another M683 seed block under this preregistration.

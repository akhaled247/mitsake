# M685: state-directed cohort-scale feasibility

**Date:** 2026-11-16  
**Type:** Data-generation feasibility only; no playing mechanism or strength claim.  
**Primary family:** Data generation (infrastructure-only; substantive-family streak unchanged).  
**Status:** Preregistered before source freeze and fresh seed reservation.

## Motivation and hypothesis

M683's 40 ordinary games produced 2 eligible roots. M684 compared 40 ordinary games with 40 state-directed games that avoided emptying the rack at bag size <=3. It produced 8/40 and 7/40 eligible roots, respectively; directed games all ended by six scoreless turns, and the overall yield did not improve. The split counts were noisy (directed 5/20 development and 2/20 heldout).

M685 tests the narrower hypothesis that the frozen state-directed generator has an eligible-root rate high enough that 100 independent games per split can supply the ten-root minimum. This is a sampling-feasibility question, not a claim that state-directed generation is superior to random self-play.

## Frozen method

- Reuse the exact M684 `GeneratorAgent` mechanism without modification: at bag count <=3, select uniformly among legal plays predicted to leave at least one tile after available refill; otherwise pass. Above bag 3, delegate to seeded RandomAgent.
- Run 200 fresh NWL23 games with both seats using that generator. Seeds 6850001-6850100 are development; 6850101-6850200 are heldout.
- Capture only the first M683-eligible public root/game: acting rack 7, bag 1-3, opponent rack nonempty, and 4-40 legal plays. Persist public board, acting rack, unseen multiset, scores, public history, and counts only. No opponent rack or ordered bag is serialized.
- Complete every source game to terminal within 120 plies; verify tile conservation after each game. One attempt, no replacement.
- Primary result: eligible game counts in each 100-seed split. Feasibility passes at >=10 in both splits. No root action ranking, exact values, MCTS simulations, or heldout algorithm outcomes are computed.
- If the floor passes, this establishes only a usable candidate public-state pool. A separate preregistered exact-oracle feasibility step must precede any MCTS value run. If the floor fails, stop and change the state-generation design; do not widen criteria or add seeds to M685.

## Falsification and separation

Fewer than ten eligible roots in either split falsifies the registered sample-size sufficiency claim. The 100 roots per split, not the two M683 or fifteen M684 roots, are the independent seed units. Historical M683/M684 states are context only and will not be pooled, ranked, or reused. No Macondo seeds or hidden rack labels are used.

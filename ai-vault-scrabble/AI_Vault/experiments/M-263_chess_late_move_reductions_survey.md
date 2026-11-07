# M-263 survey: late-move reductions for bounded PEG

## Evidence motivating the transfer

EX-247's 6-second PEG package completed its balanced two-world screen at four decisions but finished only five stage-one physical worlds, with no finalist reaching depth three over all eight worlds. Its transposition table had 3,114 probes and no hits or cutoffs. The limiting evidence is search work per decision, while no reuse was measured.

## Mechanism from chess search

Stockfish's official `search.cpp` implements reduced-depth searches for later moves (LMR) inside alpha-beta and conditionally performs a full-depth search when a reduced search appears competitive. This uses the assumption that well-ordered leading moves deserve full search first, while later alternatives can initially receive less work. Source: [Stockfish `search.cpp`](https://github.com/official-stockfish/Stockfish/blob/master/src/search.cpp) (GPL-3.0; mechanism and attribution only, no code/constants/data copied).

This transfer fits Mitsake's `bounded_peg_alphabeta_tt` better than a new evaluation model: actions are already ordered by immediate spread contribution, alpha-beta already maintains bounds, and the three-ply horizon leaves little room for overhead. The proposed original implementation will reduce one ply for late moves only when the current depth is at least three and the move index is at least four. If its reduced value challenges the current alpha/beta bound, it will be re-searched at the full remaining depth. The principal move and the first three alternatives remain full depth. The table will be disabled for this treatment so the intervention is LMR itself, not another TT package.

## Hypothesis

At the same 6,000 ms decision cap, LMR will let bounded known-rack one-bag continuations finish more finalist-world searches at the existing three-ply target. Better completion coverage may improve move choice compared with the EX-182 6,000 ms matched control; it cannot clear the rung. Exploration evidence will be compared against that matched control, and any later promotion attempt must use the frozen EX-182 court and fresh seeds.

## Falsification risks and gates

- Immediate score order may be a poor predictor of continuation value. LMR can then fail to re-search a tactically important late move and prune the best line.
- Low branching positions may have no late moves, while high branching positions benefit most. Report eligible nodes, reduced searches, full-depth re-searches, completed worlds/finalists, and fallback counts.
- Search can still hit the 6-second cap; it may use the budget without improving either completed-world coverage or strength.
- The bounded PEG continuation uses a greedy terminal estimate at depth zero. Tests will compare LMR against the unreduced oracle on small known-rack positions, including adversarial positions where the best action is late in score order. The test must establish re-search behavior and quantify the expected selective divergence instead of asserting exact equivalence for all states.
- No source code, tuning constants, or data tables are copied from Stockfish.

## Disposition plan

Use fresh treatment and matched-control screens at 6,000 ms, capped at two hours each. If treatment is clearly harmful, fails activation/telemetry, or provides no completed-world coverage, stop. Otherwise continue only with diagnostic merit within the 8-hour effort ceiling; any exploration confirm is capped at four hours combined. The official EX-182 promotion court and significant-win threshold remain unchanged.

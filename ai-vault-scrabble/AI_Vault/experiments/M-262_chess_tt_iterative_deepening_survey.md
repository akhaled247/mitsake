# M-262 survey: chess transposition tables and iterative deepening for bounded PEG

## Why this mechanism now

EX-246's treatment spent 5,856.5 ms in its single PEG activation, selected four finalists, completed zero of their physical-tile worlds, and fell back. Its stage-zero evaluation used almost the whole six-second decision cap, leaving no time for the three-ply continuation. The next package must reserve compute for refinement and use that remainder efficiently.

## Transfer from chess search

Marsland's empirical alpha-beta comparison tested iterative deepening, aspiration search, memory tables, and principal variation search. It describes completed shallow iterations feeding move ordering for the next depth, and transposition entries carrying depth, value, and exact/lower/upper-bound type. The paper reports iterative deepening as effective when paired with memory or aspiration search, while warning that principal-variation changes can make iteration overhead unhelpful ([IJCAI 1983 paper](https://ijcai.org/proceedings/1983/184)). Stockfish's public search loop uses iterative deepening and a transposition table; its terminology docs describe both as consecutive deeper searches and stored prior positions ([Stockfish search.cpp](https://github.com/official-stockfish/Stockfish/blob/master/src/search.cpp), [Stockfish terminology](https://official-stockfish.github.io/docs/stockfish-wiki/Terminology.html)).

Transfer only the algorithmic mechanism. Stockfish is GPL-3.0; no source code, tuned constants, data, or tables will be copied. The implementation uses Mitsake's state keys, legal move generation, and `GameSnapshot` transitions.

## New package hypothesis

EX-247 combines three parts into a single clocked search policy: cap stage zero at 1,500 ms and evaluate all root candidates over the same two physical one-bag worlds in round-robin order; reserve the remaining 4,500 ms for the top four; then run iterative depths 1–3 over each of the eight physical worlds with a bounded transposition table storing search depth, bound type, value, and best action. The policy returns a refined value only if every finalist completes every world at depth three. Otherwise it falls back atomically to the completed stage-zero comparison (or the ordinary EX-182 chooser if stage zero did not complete its balanced screen).

This changes the use of the 6,000 ms budget and adds TT-backed iterative deepening; it is not a horizon, trial-count, or evaluator retune. The paired stage-zero world subset ensures candidate comparisons use the same hidden-tile outcomes. Full physical-copy weighting remains in the final eight-world estimate.

## Falsification risks

- Two-world screening may exclude the eventual best move; report stage-zero ranks and finalist regret relative to any completed all-candidate values available in diagnostics.
- Scrabble positions may have fewer useful transpositions than chess positions, and a TT may add hashing overhead without saving move generation.
- Iterative deepening can waste time when the best line changes; retain only fully completed iterations and make depth-three completion mandatory for refinement.
- A hard 1,500/4,500 ms split may be poor across positions. It is frozen for this experiment and will not be adjusted after results.
- One-bag positions remain uncommon; report eligible decisions and do not treat a panel without treatment activation as evidence of strength.

## Decision

Register EX-247 as a single integrated package with a matched 6,000 ms EX-182 control. Keep the EX-182 1,200 ms promotion court unchanged. A crushed screen or absent/zero completed PEG worlds stops the package; no confirmation follows a fidelity failure.

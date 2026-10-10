# Master plan

Phase 0 and the runnable part of phases 1–3 are in the tree. Phases 4–7 are not.

| Phase | Intent | State |
| --- | --- | --- |
| 0 | Environment, research, vault, stack | Done for the first pass. Notes in `RESEARCH_INDEX.md` and `STACK_DECISION.md` |
| 1 | Board, tiles, scoring, a move generator, CLI, tests | Done |
| 2 | Completeness checks, tile invariant, endings, save/load | Done on the tests named in `CURRENT_STATE.md`. Not audited against Quackle |
| 3 | Random, greedy, heuristic, a small search, a baseline match | Done. Heuristic did not beat greedy |
| 4 | Faster simulation, rack inference, endgame solver, external opponents | Next. See `NEXT_ACTIONS.md` |
| 5 | Self-play data and a small evaluator, only if a preregistered test says it beats the heuristic at the same time budget | Not started |
| 6 | Ablations chosen from the match record | Not started |
| 7 | Install docs, fixed configs, model cards, an honest strength statement | Partially started: README, tests, and this vault. No release |

The next engineering bet is speed of legal-move generation under simulation, then an endgame solver. A learned evaluator waits until HY-001's question has a positive answer on a fresh sample, or until a new hypothesis says the model is predicting something the heuristic cannot.

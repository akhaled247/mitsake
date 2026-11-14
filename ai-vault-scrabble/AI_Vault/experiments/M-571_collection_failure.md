# M571 collection failure: pinned Macondo endgame panic

**Disposition:** infeasible under the registered minimum. No action-support or search-strength metrics were computed. No retries or seed replacements were made.

## Collection

- Seeds 20269938-20269943 completed six terminal games.
- Seed 20269944 began a seventh game and produced 19 turn rows before Macondo v0.13.9 SIMMING_BOT panicked. The panel process exited nonzero; no panel summary JSON was written.
- Total retained stream: 169 rows, including the incomplete seventh game. The final recorded turn was Mitsake's 101-point play with six tiles left in the bag; the next Macondo turn would enter the pinned source's `unseen <= 7` endgame branch.
- This is below both preregistered minimums (30 complete games and 400 legal plays). The treatment comparison was not run and no outcome values were inspected.
- All 30 pre-run implementation hashes still match. The complete seed block is retired without replacements.

## Source-level lead


M572's read-only audit located the failure mechanism in the pinned v0.13.9 source. `negamax.Solver.Solve` derives the returned sequence from the principal variation after search; if iterative deepening returns `context.DeadlineExceeded`, `Solve` changes that error to nil and can return an empty sequence when no iteration completed. `endGameBest` then returns `seq[0]` without checking its length. Earlier preserved helper logs from this exact version record `context deadline exceeded`, followed by `index out of range [0] with length 0` at that expression. M571's own process transcript was not retained, so its specific trigger is strongly consistent with this confirmed recurring deadline path, but not independently proven from M571's stack text. See `M-572_macondo_endgame_panic_source_audit.md`.

Do not reinterpret the six games as an action-policy sample or use replacement seeds. Any retry must be a new preregistered cohort with an explicit, fair opponent clock protocol; silently patching the pinned opponent or recovering a move after timeout would alter the benchmark policy.

## Reproduction and artifacts

The original fixed command is in the session execution record. Partial turn stream: `bench-external/M-571_macondo_simming_20269938_40games_turns.jsonl`. Freeze: `M-571_implementation_freeze.json`. Integrity/count audit: `M-571_collection_failure_audit.json`.

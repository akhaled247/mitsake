# M572: Macondo v0.13.9 endgame deadline panic source audit

**Status:** Source-level cause confirmed; no code or benchmark binary changed. This is an opponent/harness reliability finding, not a Mitsake strength result.

## Question and method

Does the recurring Macondo SIMMING_BOT endgame panic arise from a reproducible flaw in the pinned deadline/result path, and can the existing evidence identify the mechanism without modifying the opponent?

Inspected the local Go module at `C:\Users\abdul\go\pkg\mod\github.com\domino14\macondo@v0.13.9`, the repository's preserved M524/M546 logs, and M571's partial trace. Cross-checked the two relevant files against the public v0.13.9 source: [ai/bot/elite.go](https://github.com/domino14/macondo/blob/v0.13.9/ai/bot/elite.go) and [endgame/negamax/solver.go](https://github.com/domino14/macondo/blob/v0.13.9/endgame/negamax/solver.go). No external code was copied.

## Findings

1. `eliteBestPlay` dispatches to `endGameBest` when unseen tiles are at most seven. The last M571 row empties a six-tile bag, so the next Macondo choice would enter that branch.
2. `endGameBest` runs `Solver.Solve`, checks its returned error, and then unconditionally returns `seq[0]`.
3. `Solver.Solve` obtains the returned sequence from the principal variation after search. It converts `context.Canceled` and `context.DeadlineExceeded` to a nil error before returning. If the search did not complete an iteration, the principal variation can still be empty; the caller then panics on index zero.
4. Preserved M524 and M546 helper logs directly show `context deadline exceeded`, then `index out of range [0] with length 0` at `endGameBest`'s `seq[0]`. M571 itself retained only a stack reaching the endgame dispatch, not its leading panic text. Therefore the common mechanism is confirmed for the pinned version, while attribution of M571's particular panic to a deadline is strongly supported, not directly logged.
5. M571 retained 169 transitions (six complete games and one partial game) before failure. Its 30-game/400-play minimum was not reached; no union-support metric is valid.

## Interpretation and constraints

The immediate operational bottleneck is the opponent's endgame timeout behavior, not evidence against the reply-support hypothesis. A patched fallback move, swallowed timeout, or changed deadline would change opponent behavior precisely in the positions that trigger the bug; such a panel cannot be silently treated as the same pinned SIMMING_BOT benchmark. The M571 seed block remains retired. Any new cohort requires a separate preregistration and a clock protocol applied consistently and recorded for both players where strength is measured.

No reliable route to keep the exact pinned policy running through pathological endgames was established in this audit. The next research step should avoid another unchanged 12-second Macondo cohort. First quantify the time distribution and endgame deadline incidence already recorded in prior cohorts; then preregister a bounded feasibility probe at one higher Macondo allowance before committing a large seed block. If a higher allowance still fails or exceeds the panel cap, switch the action-policy diagnostic to a separately specified, stable opponent and keep its conclusions scoped to that opponent.

## Reproduction

- Local source: `C:\Users\abdul\go\pkg\mod\github.com\domino14\macondo@v0.13.9\ai\bot\elite.go` and `...\endgame\negamax\solver.go`.
- Preserved exact panic logs: `M-524_treatment.log` and `M-546_panel.log`.
- M571 partial trace and disposition: `bench-external/M-571_macondo_simming_20269938_40games_turns.jsonl`, `M-571_collection_failure.md`, and `M-571_collection_failure_audit.json`.
- No experiment command is applicable; this was a read-only source audit.

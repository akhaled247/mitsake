# M-261 survey: staged, outcome-aware one-bag search

## Finding

EX-210 already replaced random sampling with deterministic enumeration of every possible final bag tile, but it still valued each world with the ordinary depth-2 rollout. It did not search the known-rack endgame that follows the draw. EX-210's 10-game confirm was ambiguous (mean −13.1; 95% CI −71.2 to +45.0), so its one-bag enumeration is not being repeated as the treatment. The untried mechanism is a second, deeper search stage for the leading root candidates after the exact hidden-tile split is known.

## External mechanisms and transfer

Macondo v0.13.8 routes one-tile-in-bag states to a pre-endgame solver. Its local GPL source documentation describes enumerating each possible bag tile, assigning the complementary unseen tiles to the opponent, solving the resulting known-rack endgames, and using bounded endgame depth with greedy continuation when the cutoff is reached. Mechanism references: `.tools/macondo-src/docs/howitworks.md`, `.tools/macondo-src/docs/manual/preendgame.md`, and `.tools/macondo-src/preendgame/README.md` at the pinned source revision `d69baf9`.

MAGPIE documents a related staged PEG schedule: cheaply evaluate all candidate moves, keep a narrowing top-K set, and spend later stages on higher-fidelity scenario/endgame evaluation. Its README explicitly describes scenario enumeration, root-candidate halving, and exact endgame solves for bag-emptying leaves ([MAGPIE README](https://github.com/jvc56/MAGPIE/blob/main/README.md), especially the “Solving a pre-endgame” section). MAGPIE is GPL-3.0; Macondo is GPL-3.0. This experiment transfers only the search mechanism. No GPL source, constants, or tables are copied.

## Proposed original implementation

Keep the existing depth-2 exact one-bag enumeration as stage zero. When `bag_count == 1` and the unseen pool contains exactly the opponent rack plus one tile, rank candidates by their stage-zero mean. Refine only the four leading candidates by evaluating every physical unseen tile as the bag draw, assigning the remaining tiles to the opponent rack, applying the root play and refill through the existing Rust game transition, then searching the known-rack bag-empty continuation to a fixed shallow ply horizon with terminal-aware greedy completion. Aggregate completed-world final spread equally over tile copies. Only select among candidates that completed all eight worlds; if the fidelity stage cannot finish within the decision budget, retain the stage-zero chooser.

This is not EX-210's enumeration-only mode: it adds a distinct known-information continuation and multi-fidelity candidate refinement. It does not enlarge the general exact-endgame threshold, infer a hidden rack before the final draw, use a win-probability curve, or change the standard depth-2 policy outside the one-bag state.

## Risks and gates

- Stage-zero top-four pruning can discard a strategically strong candidate. Preserve and report each candidate's stage-zero rank and the stage-zero winner; compare finalized scores only among the preregistered finalists.
- The bounded continuation must apply refill, pass, go-out, scoreless-ending, and score-settlement rules through Rust's `GameSnapshot` transitions. Verify against Python `Game.apply` witnesses before strength panels.
- A greedy horizon can mis-rank endgames. Keep the ply horizon fixed before testing and report terminal versus horizon-evaluated world counts.
- The 6,000 ms hard decision cap must cover enumeration, refinement, and fallback. Any incomplete finalist set must fall back as a whole; do not select a biased partial world subset.
- Exact one-bag cases are infrequent. Report the number of eligible decisions and completed PEG worlds in both treatment and control; a panel with too few eligible positions is inconclusive about mechanism coverage.

## Disposition and seed registration

The experiment is preregistered as EX-246 after reserving fresh seed blocks in `docs/plan/benchmark-seeds.md`: treatment screen `20264626–20264630`, matched-control screen `20264631–20264635`, treatment exploration confirm `20264636–20264645`, matched-control exploration confirm `20264646–20264655`, and hasty guardrail `20264656–20264660`. These blocks were registered before the EX-246 preregistration and before code changes.

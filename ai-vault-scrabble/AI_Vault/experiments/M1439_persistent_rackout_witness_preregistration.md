# M1439 preregistration: persistent rackout witness proof screen

## Question

Can a sound fixed-rackout-witness certificate prove a nonterminal win on public bag-zero roots where the logged production action allows an immediate opponent rackout win, within 250 ms/root? This tests a narrow proof mechanism, not a policy or strength change.

## Frozen cohort and baseline

Use the 40 outcome-blind exact opponent-win threat roots from M1438. Select 23 by SHA-256 ordering of public seed/game/turn identifiers, independent of all M1438 proof outcomes. Exclude the first three as smoke and screen the next 20. These are existing local development states and do not consume or reuse match seeds. Compare certificate coverage to the already recorded M1438 100 ms root-proof completion on the same roots; no new baseline proof budget or cohort is chosen after results.

## Mechanism

For each root, consider the four native static-equity top actions plus the logged production action. Ignore root actions that end the game, since direct rackouts are the already-tested M1420 mechanism. After each remaining action, enumerate the acting player's legal full-rack plays as candidate witnesses. For each witness, enumerate every legal opponent play plus pass. Apply each reply with `Game.apply`; a terminal reply is acceptable only if the root player still wins. On every nonterminal reply, apply the exact same witness to the changed board and rack and require a terminal root-player win. A witness surviving every opponent reply is a sound win certificate. Any illegal witness, non-winning terminal branch, incomplete enumeration, or timeout returns no certificate. No sampled reply set counts as proof. Different witnesses per branch are outside this screen.

Stop each root at 250 ms wall time. Measure candidate actions, witnesses, full opponent replies visited, proof certificates, baseline M1438 root proof coverage, and actual wall/CPU. Persist only public root IDs and aggregates; no board, rack, move notation, scores, or game outcomes.

## Advancement

Advance this proof mechanism only if at least one nonterminal witness certificate is found among the 20 main roots, its full reply enumeration is complete, and per-root wall time is <=250 ms. This only merits a separately registered fresh development confirmation and an implementation/clock feasibility review. It does not authorize a source integration, game-strength claim, official seed use, or default change.

## Ownership and integrity

M1439 owns its script and artifacts. It reads the frozen M1438 threat flag and public M1372 states, uses the already loaded native build, and makes no shared source/routing changes, rebuilds, or matches while the coworker is active. Freeze the source, data and native binary hashes before smoke.

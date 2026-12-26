# M1440 preregistration: branch-adaptive rackout witness screen

## Question

M1439 found no win certificate from one fixed own-rackout placement across all opponent replies. Does allowing a different exact own-rackout witness for each opponent reply prove a nonterminal win on any fresh tactical threat root within 250 ms/root?

## Cohort

Use the 17 M1438 opponent-win threat roots not used in M1439's smoke or main cohort. Select by SHA-256 public root ID. Exclude the first two as smoke and screen the remaining 15. They are distinct public root states and pairing clusters from M1439's analyzed cohort. No game outcome or M1438/M1439 proof result is used for selection. This is a diagnostic over existing development states; no new/official match seed is used.

## Frozen certificate procedure

For each root, consider the native static-equity top four and the logged production action. Ignore actions that end the game, since direct root rackouts are the M1420 mechanism. For each other action, enumerate every opponent legal play plus pass. For each reply, apply it with `Game.apply`. A terminal branch is covered only when the root player wins. On a nonterminal branch, enumerate the root player's complete legal set and test each full-rack play by applying it; that reply is covered if at least one such play ends in a root-player win. A root action is certified only when every opponent reply is covered. Unknown, illegal or timed-out work never counts as a certificate.

Use one 250 ms wall budget per root across its candidate actions. Report root-action counts, all opponent replies, replies with at least one winning rackout, complete certificates, timeouts and wall/CPU. Record no rack, board, move, score or game-outcome data. A returned certificate is an exact universal proof from complete legal action generation and local WESPA settlement.

## Gate and ownership

Advance only if at least one nonterminal certificate is complete among the 15 main roots, no reply was omitted from that certificate, and its root time is <=250 ms. Otherwise stop this branch-adaptive route. A pass supports only a new independent diagnostic and implementation review, not integration, strength, match-seed reservation, or a default change. M1440 owns its script and files; do not edit shared source/routing, rebuild native, or consume seeds while the coworker is active.

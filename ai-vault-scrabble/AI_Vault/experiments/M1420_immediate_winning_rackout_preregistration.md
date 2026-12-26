# M1420 immediate winning rackout override

## Claim and mechanism

In a bag-empty WESPA-double position, a legal play that uses the entire acting rack and has `current_spread + move_score + 2 * opponent_rack_face_value > 0` ends the game with a win. The experimental flag scans the complete native root move list before top-K admission and returns the highest-scoring such play. It is off by default. The decision uses only public score, acting rack, board, combined unseen tiles, and public endgame mode.

Development evidence is in `M1420_development_preflight.md`: two disjoint hash-selected sets of 24 outcome-blind bag-empty public roots activated and changed the action on 1/24 and 2/24 roots. All three actions replayed to strictly positive terminal spreads. The initial ordered timings were confounded. A counterbalanced AB/BA rerun of the same 48 roots measured paired mean candidate-minus-control latency +1.762 ms and median -0.099 ms; no speed gain is established. This is only a development activation/correctness screen. An earlier cycle note mentioned four loss cases, but no traceable source artifact was found, so those cases are excluded.

## Cheap falsification and correctness gate

1. Re-run native unit tests for strict-positive spread, exact draw rejection, non-rackout rejection, empty-rack rejection, empty-bag gating, known score-margin gating, WESPA-double gating, and default-off behavior.
2. Reproduce the disjoint development activation screen from `M1420_development_preflight.md` against the frozen source; independently apply each triggered action and require exact agreement between predicted and replayed terminal spread.

Any mismatch, illegal action, nonpositive terminal spread, or material clock violation fails the implementation. Do not use the external panel to debug a failing rule.

## Confirmation panel (not invoked)

M1419 closed with no advance; both arm audits passed and the source freeze has been released. Reserve main seeds 20303587-20303646 for 60 fresh paired seat-swap clusters and smoke seed 20303647 for one paired cluster. Recheck the registry and live processes immediately before reservation.

Pin Macondo Zig v1.0.8 `go auto`, NWL23, WESPA-double rules, four workers per side, depth-1 6x4, matched 2,000 ms decision clocks, identical hardware and panel runner. Record W-D-L, match points, mean spread and 95% paired-cluster intervals, actual game-total thinking time by side, override count, and decision latency. Blind legal, source-freeze, routing, and clock audits precede outcome analysis. Any integrity failure retires the seed block and yields no strength inference.

## Decision rule

This panel can support an external strength claim only if its preregistered paired-cluster evidence clears the existing adoption bar: 95% CI lower bound for candidate-minus-control match points greater than zero and mean spread improvement approximately +8 or better, with all integrity audits passing. A smaller or inconclusive result leaves the flag opt-in. No champion default change follows from the retrospective M1372 count or a correctness test alone.

Before any match, reserve both blocks as RESERVED_NOT_INVOKED. Run the blind one-cluster smoke first; after its config, routing, legal replay, and clock audits pass, retire the smoke seed and mark the main block INVOKED_RETIRED immediately before the control arm. Run each main arm once, without outcome peeking between arms. Consume only after both arm audits and the paired summary pass. Any failed/incomplete arm stays INVOKED_RETIRED. No M1420 match has been run.





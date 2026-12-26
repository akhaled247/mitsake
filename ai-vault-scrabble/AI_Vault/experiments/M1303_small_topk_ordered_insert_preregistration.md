# M1303 bounded ordered insertion for small native top-K

**Status:** prospective development performance screen. M1300 showed native top-K selection used 96.5% of instrumented worker CPU; M1302 showed removing Python result conversion did not improve total throughput. Inspection found that the Rust scan sorts and truncates the top-K vector after every legal play.

## Change and falsification

For static-equity top-K with `k <= 64`, replace full sort/truncate on each candidate with stable binary insertion into descending order, rejecting candidates at or below a full vector's final value. Preserve the existing path for larger K. First compare the new accumulator against the old stable sort/truncate rule on deterministic sequences with ties across every K from 1 to 64; then compare exact selected moves on frozen M1185 public positions. Any ranking, tie-order or game-trace difference fails the change.

## Throughput screen

Run current candidate and compare its 96-game/four-worker local self-play throughput against the M1302 reference arms on the exact same 96 development seeds. Use four 24-seed rounds and report per-round wall ratios and selected-move CPU time. This is a limited screen; the historical reference data were collected with the same release Rust move generator before this one change. Keep only if exact semantics pass and geometric mean end-to-end throughput improves by >=10%, with no round >5% slower. No external match, strength claim, or default change.

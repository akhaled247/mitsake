# M846 result: transpose canonicalization passed synthetic mechanism checks

## Outcome

The one focused Rust test passed in 3.125 seconds under the M841 direct-child watchdog. Three synthetic states were evaluated in both orientations. Main-diagonal premiums matched on all 225 cells; transpose was involutive and preserved encoded blank bytes. Mapped legal root action sets matched, canonical keys matched across each transpose pair, and exact values agreed across baseline key, treatment key, and transposed views.

On the two deliberately symmetric fixtures, baseline search visited 8,446 nodes and the canonical-key treatment visited 5,736, a 32.09% reduction. Fixture 0 had value 87 and 885 baseline / 604 treatment nodes per orientation. Fixture 2, which exercised rack blanks, had value 88 and 3,338 / 2,264 nodes per orientation. The asymmetric fixture had value 87 and 885 nodes in both arms: no reuse benefit.

The candidate key canonicalizes only board bytes and retains the other baseline `StateKey` fields. Tests verified separation for rack multiset, turn, scores, consecutive-zero count, endgame mode, root player, and lexicon generation. Coordinate-bearing cached actions were not used.

## Protocol and limits

M845 selected the main-diagonal hypothesis before implementation, but the detailed M846 gates and test code were not in the required order. M846 is explicitly exploratory only, not preregistered confirmation. Attempt 01 failed before the test body because embedded CPython could not locate `encodings`; attempt 02 found a test-harness identity mismatch for one-tile placements and did not reach the solver. Both are preserved, with amendments 03 and 04. Attempt 03 supplied `PYTHONHOME` and normalized the axis label only for single-tile physical actions; it passed the frozen remaining gates.

Fixtures are dense synthetic rule snapshots, not reachable or representative Scrabble positions. No per-arm elapsed-time or CPU comparison was made, so fewer nodes do not establish a speedup. There were no NWL23 corpus inputs, game seeds, Macondo calls, strength evidence, production integration, or default/champion changes.

## Next experiment

The exact synthetic mechanism is sufficiently supported to justify a separately preregistered transfer diagnostic on fresh reachable local bagless states. It must implement a value-only canonical key behind an opt-in diagnostic seam, compare exact values/node counts and paired process CPU on the same frozen roots, and stop if real-state benefit fails to exceed key-construction overhead. Use new local positions only after auditing/reserving the seed frame; do not reuse M846's synthetic fixtures as transfer evidence. Preserve M794 as the competitive baseline.

## Reproduction

From `mitsake/scrabble_native/`, run `cargo test --no-run`. From the repository root, run the attempt 03 command recorded in `M-846_results.json`. Freeze hashes and process logs are under `M-846_source_freeze_v03.json` and `M-846_children/attempt03/`.

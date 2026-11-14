# M443: Native move generation for full rack-mobility evaluation

## Hypothesis

M441's full candidate mobility signal passed its synthetic mechanism gate, but Python move generation cost 177.546 seconds for six fixtures. M442's 8-action shortlist was fast enough but retained only 91.3% of the exhaustive next-slate width. The Rust native move generator may make the full candidate mobility evaluator practical without sacrificing the M441 choice.

## Frozen procedure

- Recreate the same six legal-board fixtures, six-tile racks, four-tile fixed draw prefix, and 12-per-component equity/score-union candidate slate from M441.
- Compute leave mobility and next-turn slate using `native_list_plays` for every candidate. Choose maximum leave mobility, breaking ties by static equity, score, and stable move key.
- For three deterministic states per fixture (first slate candidate, score-greedy candidate, and mobility-selected candidate), compare native and Python legal-move placement-key sets for both the leave-rack and refilled next-rack positions. Any mismatch fails the mechanism audit.
- Compare native mobility choice's next-turn slate with the frozen M441 Python exhaustive result on each fixture.
- Record fixture summaries, parity counts, candidate evaluation count, and total runtime only. Do not persist move identities, words, scores, or candidate-level values.

## Decision gate

Pass only if sampled move-set parity is exact, all six selected next-turn slate widths match M441, and total runtime is at most 60 seconds. Failure points to either native/Python semantic mismatch or insufficient speed; do not start a game-source pilot until resolved. Passing licenses a fresh preregistered source-feasibility pilot, not a strength claim.

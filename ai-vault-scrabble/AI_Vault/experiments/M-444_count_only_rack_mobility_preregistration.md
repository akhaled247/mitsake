# M-444: Count-only native rack mobility

## Hypothesis

M443 preserved all six M441 mobility choices with exact sampled Rust/Python legal-move parity, but full native move lists took 86.336 seconds. The existing Rust `max_play_score` path computes an exact legal-play count without materializing or converting complete `Move` records. Using its count as mobility and next-slate width should preserve the decisions while reducing runtime below 60 seconds.

## Frozen procedure

- Reuse the six synthetic legal-board fixtures, six-tile racks, fixed `E?OR` refill prefix, and the equity/score-union slate from M441/M443.
- Replace `len(native_list_plays(...))` with `native_max_play_score(...).count` for candidate leave mobility and next-rack slate width.
- Keep M443's sampled Python/Rust move-set parity audit for the first, score-greedy, and count-mobility-selected candidates, testing both leave and refilled racks.
- Compare selected next-rack widths with the frozen M441 Python exhaustive results.
- Record aggregate fixture summaries, parity totals, candidate-evaluation count, and total runtime. Do not persist move identities, words, scores, or candidate-level values.
- Synthetic fixtures only; no game seeds, public traces, or strength claim.

## Decision gate

Pass only if sampled move-set parity is exact, all six selected next-rack widths match M441, and total runtime is at most 60 seconds. A pass licenses a fresh preregistered source-feasibility pilot only. A failure is a diagnostic of the count-only cost or implementation path, not a rejection of rack mobility as a strategic signal.

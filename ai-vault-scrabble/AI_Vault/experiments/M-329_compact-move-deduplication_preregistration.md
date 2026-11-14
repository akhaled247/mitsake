# M-329: Compact exact move deduplication keys

## Hypothesis

M328 preserved all probabilities but its streaming exact softmax improved paired median native time by only 3.4%, below the 15% gate. The streaming path still uses the legacy `HashSet<Vec<placement>>` for duplicate detection, allocating and hashing a heap vector for every legal move. On this generator, each play uses at most seven placements, each representable in a fixed 14-bit cell/letter/blank code.

Hypothesis: a stack-packed `u128` key and `HashSet<u128>` used only by the streaming path will preserve exact move uniqueness and softmax results while materially reducing allocation/hash overhead.

## Frozen method

- Add an exact, opt-in compact-key path to the streaming accumulator. Encode count plus sorted `(cell index, letter index, blank flag)` tuples; prove the encoding is injective for all legal placements (board cells 0–224, letters 0–26, at most seven tiles).
- Keep the original generator and exact all-legal likelihood unchanged.
- Run correctness fixtures for duplicate single-tile discoveries across axes, blanks, repeated letters, seven-tile plays, and observed-move lookup. Compare exact probabilities and legal counts against the original path within 1e-12.
- Run paired old-versus-compact streaming timing on the same 20 M315 states ×64 rack worlds, alternating order. Record paired median improvement, p90, max, and parity. No strength or likelihood refit.

## Gates

Any code collision, legal-count mismatch, or probability error above 1e-12 rejects the implementation. The performance gate requires at least 15% paired median speedup and no p90 regression. If it fails, preserve the exact result and stop micro-optimizing hash representation; the next investigation must target GADDAG/anchor traversal or a different inference/search formulation.

No production default change, strength panel, or benchmark seed use is authorized by this diagnostic.

## Bound

One implementation, focused correctness checks, native release build, and 20-state paired timing screen; 30-minute cap. Preserve raw output and reproduction command in the result report.

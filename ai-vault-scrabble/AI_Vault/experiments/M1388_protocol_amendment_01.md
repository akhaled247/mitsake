# M1388 protocol amendment 01 - timing measurement correction (pre-outcome)

The first M1388 run stopped before outcomes because the top-three parity audit was executed inside the timed decision window. The correction executes the parity audit in a separate prior call on the same root/seed/rack stream, then times only the ordinary level5_mix decision. Both audit and timed calls must reach the same action; exact ordered top-three parity remains required for every reply state. The source freeze was refreshed to the corrected runner hash before execution. No outcomes, roots, criteria, seeds, or engine behavior changed.

Corrected runner SHA256: 59a627d8504fa1a96784b08e67b34c92c7f9081e5d1c90ce04b741cca0468272 (also serializes smoke metadata without Move objects before writing the action lock; no outcome opened)

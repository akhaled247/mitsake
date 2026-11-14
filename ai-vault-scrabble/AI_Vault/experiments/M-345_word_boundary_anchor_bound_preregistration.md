# M-345 preregistration: legal word-boundary constraints for anchor bounds

## Question and hypothesis

M-343/344 bounds were admissible but nonselective because their intervals ignored word-boundary structure. Every actual main word must include any existing same-line letters immediately before or after its endpoint. Enforcing this necessary condition may remove impossible high-scoring intervals without requiring a new search architecture.

H345a: adding the exact endpoint constraint (an interval may not start immediately after or end immediately before an occupied same-line square) preserves zero violations and yields >=20% anchor selectivity on >=12/20 M-335 states.

## Treatment and oracle

Use the M-344 rack-aware bound unchanged except reject an interval when its preceding square is occupied (unless at board edge) or its following square is occupied (unless at board edge). Keep all other relaxations, including ignored word validity and cross masks. Compare with exhaustive native legal-move enumeration and exact move scores, assigning each move to every anchor it covers.

## Gates

Repeat the same 20 positions. Correctness requires zero violations. Support only if zero violations and the selectivity threshold is met. If correct but nonselective, stop refining geometric interval bounds and prioritize prefix-reachability bounds inside GADDAG traversal. No engine behavior changes, competitive seeds, strength claims, or default changes. Registered 2026-11-07 before implementation/results.

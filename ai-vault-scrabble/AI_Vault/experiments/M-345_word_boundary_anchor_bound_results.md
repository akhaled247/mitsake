# M-345 results: word-boundary-constrained anchor bounds

**Disposition:** The added endpoint condition preserved admissibility but did not create useful selectivity. Stop refining interval-only anchor bounds on this workload.

## Results

- 20/20 positions; 27,526 exhaustive legal moves and 1,174 anchors.
- Bound violations: **0**.
- Median pruning fraction: **0%**; only one position pruned any anchors (5.8%), and none reached the registered 20% threshold.
- No engine behavior changed.

The endpoint constraint is a valid necessary condition, but its removal of impossible spans did not tighten the maximum enough. Across M-343–M-345, increasingly realistic geometric and rack relaxations remain too loose. The next experiment should move the bound into the GADDAG prefix traversal, where lexical reachability and remaining rack can constrain the subtree directly.

## Artifacts

- [Preregistration](M-345_word_boundary_anchor_bound_preregistration.md)
- Raw audit: `M-345_word_boundary_anchor_bound_audit.json`
- Harness: `mitsake/scripts/m345_word_boundary_anchor_bound_audit.py`
- No competitive seeds or strength claim; defaults unchanged.

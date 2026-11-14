# M-343 results: anchor score-bound audit

**Disposition:** The proposed bound was admissible but had no pruning selectivity. Reject this bound as a search mechanism; retain the counterexample as guidance for a rack-aware bound.

## Results

- All 20 registered positions completed. Exhaustive oracle covered **27,526 legal moves** and **1,174 anchors**.
- Bound violations: **0**. The optimistic formula safely exceeded every legal move score for each anchor that move covered.
- Median fraction of anchors whose bound fell strictly below the global best legal score: **0%**; this was 0% on all 20 positions, versus the preregistered 20% target on 12 positions.
- No moves were pruned and no search behavior changed.

The bound's main weakness was assigning every new square an unavailable 10-point tile. This was safe but extremely loose. M-344 will retain the same premium/cross-word upper-bound derivation while assigning the actual rack's tile values to interval cells in the score-maximizing order. This remains optimistic because it ignores word legality, but may be more selective.

## Artifacts

- [Preregistration](M-343_anchor_bound_admissibility_preregistration.md)
- Raw state audit: `M-343_anchor_bound_audit.json`
- Harness: `mitsake/scripts/m343_anchor_bound_audit.py`
- No competitive seeds, strength claim, or default change.

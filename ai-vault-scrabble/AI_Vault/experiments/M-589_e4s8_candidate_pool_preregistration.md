# M589 preregistration: bounded E4+S8 candidate pool

**Date:** 2026-11-13. **Class:** opt-in algorithm implementation and correctness screen; no playing-strength claim.

## Motivation and hypothesis

M588 found that E4+S8 covered +4.05 percentage points more Macondo actions than E4+S4 (game-cluster 95% interval +2.62 to +5.48pp), while keeping the deduplicated support at <=12 moves. The wider support had lower conditional static equity and score. The current `equity_score_union` generator takes up to `candidates` moves from each ranking (E12+S12 at the EX-182 setting), which can produce up to 24 roots. Add an opt-in fixed E4+S8 generator so a later equal-clock experiment can test whether a compact diverse root set trades breadth for more work per root.

Hypothesis for this implementation screen: the new pool returns exactly the deduplicated union of equity top four and immediate-score top eight, in stable equity order, never exceeds 12 roots, remains legal, and is accepted by both Rust and Python depth-2 paths. No claim is made here that it improves search quality or strength.

## Frozen correctness procedure

- Add a new candidate-pool value `equity4_score8`; keep existing pool behavior unchanged.
- Test controlled boards/racks with ties, overlap, fewer than 12 legal plays, blanks, and at least one position where score-top8 contains a move outside equity-top4.
- Independently construct the expected root set from the full legal-play list and verify membership and ranking exactly. Every returned move must be legal and support size <=12.
- Verify constructor/CLI acceptance and one opt-in decision through Rust search plus the Python fallback path; both must return legal actions and expose the same static root candidates.
- Build the release extension if the test path uses the extension. No competitive seeds or outcome metrics are used.

## Falsification and scope

Any membership/order mismatch, illegal move, >12 roots, incompatible engine path, or changed output from existing candidate-pool modes falsifies the implementation hypothesis. If all checks pass, the feature remains opt-in and becomes eligible for a separately preregistered equal-clock exploratory strength screen. No default, champion, EX-182 court, or promotion threshold changes.

## Provenance

The candidate-set hypothesis comes from M588's frozen support diagnostic and Macondo's public technical description of move generation/equity ordering. No external implementation code is copied.

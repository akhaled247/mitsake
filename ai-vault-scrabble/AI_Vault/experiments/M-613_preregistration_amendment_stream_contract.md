# M-613 amendment: streamed action and interruption contract

**Recorded before implementation.** This amendment clarifies the callback boundary and safety behavior without changing the hypothesis, arms, fixtures, budgets, metrics, or gates.

- The streamed generator emits each unique legal play as soon as the existing GADDAG traversal records it. A shared stable placement-identity set must deduplicate across anchors and orientations exactly as the full-list path does.
- Search applies and evaluates an emitted move before requesting the next move. If that recursive search proves `alpha >= beta`, the callback stops the remaining GADDAG traversal at that node. A cutoff is a completed minimax bound, not a timeout and not an exact value unless the existing transposition-bound classifier says so.
- `Pass` is considered after all generated plays, matching the baseline's stable generator order. It may be skipped only after a valid alpha-beta cutoff.
- If the deadline expires during traversal or a recursive child, propagate an incomplete result. Do not memoize any node whose full required action set was not searched or whose move generation was interrupted for time.
- Arm B fully materializes the same unique play set in GADDAG emission order and searches it with `Pass` last; it isolates the ordering change from Arm A. Arm C uses that order but removes the all-moves vector and can stop before generating remaining siblings after a valid cutoff.

The experiment remains development-only and retains all registered correctness and mechanism gates. This amendment was added to the input freeze before implementation.

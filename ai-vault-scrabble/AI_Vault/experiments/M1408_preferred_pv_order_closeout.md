# M1408 closeout — production-move-first ordering reduced exact proof completion

**Verdict: reject preferred-first ordering.** On 300 fresh local bag-empty roots, ordinary mode-2 alpha-beta completed 77/300 proofs (25.7%); promoting the production 6×4 move to the first root reduced completion to 31/300 (10.3%), a paired-root completion-rate difference of −15.3 percentage points. The two variants agreed on all 30 roots where both completed. No exact solver cap or production decision cap was exceeded.

The production move is often category-optimal when proved, but proving that move first can spend the fixed deadline establishing that it is not a win before the solver reaches an alternative winning root. The optional API was not promoted. Its source patch is retained beside the frozen source hashes for reproducibility; the engine source is reverted to its pre-M1408 behavior.

Focused native promotion/parity test passed, and the release extension built. The test established that the preferred legal action moved to the front without pruning/reordering the remaining roots. Evidence: `M1408_results.json`, `M1408_progress.jsonl`, `M1408_smoke.json`, source freeze, and `M1408_source_patch.diff`.

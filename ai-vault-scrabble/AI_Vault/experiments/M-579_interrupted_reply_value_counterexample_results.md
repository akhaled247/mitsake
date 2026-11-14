# M579 results: interrupted reply value counterexample

**Disposition:** deterministic mechanism counterexample confirmed; no frequency or strength inference.

The frozen test passed. At visit budget 39 (40 visits observed), an interrupted traversal returned a legal partial reply worth 6 points while exhaustive move generation found a 20-point best reply. Thus an interrupted best-reply traversal can understate the complete maximum by 14 points on this small fixture. `BestPlayResult` returns the best found reply without a completeness field; the interruption is only observable through the broader guard/statistic.

This proves the movegen API can return a partial-prefix value, not that the depth-2 caller consumes it or that competitive play is affected. Source inspection found that the depth-2 caller checks the shared cap immediately after reply generation; on expiry it marks the trial incomplete, restores the RNG, and uses the existing depth-1 fallback value. Thus this counterexample does not establish reply-value contamination in the target search path. M581 separately investigates the root-generation path, which can return no move and reach SearchAgent's exchange/pass fallback.

Reproduction: `cargo test interrupted_best_reply_can_underestimate_exhaustive_maximum_m579 -- --nocapture` from `mitsake/scrabble_native/`. Output: `partial_score=6 exhaustive_score=20 visit_budget=39 visited=40`.


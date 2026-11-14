# M578 results: reply truncation fixture failed

**Disposition:** the preregistered fixture-specific prediction failed; no change to the broader partial-search question.

The targeted Rust test searched visit budgets 1..128 on the frozen empty-board A/S/T/E rack fixture but found no interrupted nonempty reply below the exhaustive best. The fixture rack made all available plays tie at the maximum, so a traversal prefix could not expose score underestimation. The focused command failed at the registered assertion, as required by the test's falsification rule.

No strength or action-policy metric was computed. The fixture was not changed under M578. A separately preregistered M579 used a delayed high-value J play to create score separation.

Reproduction of the failed M578 assertion: `cargo test interrupted_best_reply_can_underestimate_exhaustive_maximum -- --nocapture` from `mitsake/scrabble_native/`.


# M-396 ? analysis invalid before evaluator calls

The 40-game public-position collection completed and M-310 passed 40/40 with no exclusions/privacy violations. The move-regret analysis did **not** start: the cloned M-396 runner still expected `M-394` in the input-freeze identity and rejected the correctly labeled M-396 input freeze. This happened before root extraction and evaluator calls. There is no move-regret statistic or strength inference.

The M-396 collection and audit remain valid as public-position acquisition. Its seeds are consumed and will not be recollected or replaced. Because no M-396 positions/results were analyzed, preregister M-397 as a single exploratory diagnostic replay using this same audited trace, with corrected experiment identities and a separate RNG namespace. This replay is reused-state evidence, not an independent confirmation. No outcomes/hidden racks are method inputs.

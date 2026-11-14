# M578 preregistration: cooperative reply truncation counterexample

**Status:** preregistered before test execution. **Type:** deterministic correctness diagnostic; no strength or promotion claim.

## Hypothesis

When the cooperative movegen deadline interrupts a reply traversal, `generate_plays_best` can return the best reply found in the partial prefix. Because its return type carries no completion flag, depth-2 search may consume that prefix maximum as though it were exhaustive. A deterministic small fixture should produce an interrupted legal reply whose score is strictly below the exhaustive maximum.

## Frozen fixture and method

Use the existing Rust movegen test fixture: empty board; lexicon `AT, ATE, ATEA, CAT, CATS, SAT, TAS, SEA`; rack A/R/S/E; permissive cross masks. First compute exhaustive `generate_plays_best`. Then enumerate deterministic node budgets with the existing test-only visit hook, resetting it for every call. Seek a call where the guard reports interruption, a partial reply exists, and its score is lower than the exhaustive reply score.

No production source or default changes are included. The sole code change is a focused unit test in the existing native movegen test module. Run only the M578 targeted Rust unit test. If no such budget is found through the preregistered bounded search range of 1..128, classify the proposed fixture as failing to demonstrate the mechanism; do not change the fixture after seeing results.

## Falsification and limits

The hypothesis is supported only by an interrupted result with `0 < partial_score < exhaustive_score`, plus the existing API shape showing that `BestPlayResult` exposes no completeness field. Failure to find such a case within budget falsifies this fixture-specific prediction, not all partial-search bias. This diagnostic does not quantify competitive impact, frequency, or the effect of a mitigation.


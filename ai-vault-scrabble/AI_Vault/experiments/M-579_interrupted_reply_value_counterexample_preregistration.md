# M579 preregistration: delayed high-value reply under cooperative cutoff

**Status:** preregistered after the M578 fixture failed. **Type:** deterministic movegen correctness diagnostic; no strength or promotion claim.

## Hypothesis

An interrupted `generate_plays_best` traversal may return an earlier legal, lower-score reply even when a higher-scoring reply exists later in traversal. M578's fixture was uninformative because all rack-available replies tied at the maximum. M579 uses a deliberately separated score ordering to test the same causal mechanism.

## Frozen fixture and procedure

- Empty board; lexicon `AT, ATE, JAR`; rack A/T/E/J/R; permissive cross masks.
- Compute the exhaustive best reply first.
- Iterate deterministic test visit budgets 1..128, resetting the existing test-only counter and deadline guard for each call.
- Pass only if an interrupted call returns a legal partial reply with score strictly below the exhaustive best.
- Add one native unit test in the existing movegen test module; run only that test.

The fixture was selected by reasoning about tile values and alphabetic traversal after M578's tied-score failure. It is a deterministic mechanism counterexample, not an independent sample and not a playing-strength measure.

## Falsification

If no lower-scoring nonempty partial reply is found in budgets 1..128, this fixture-specific prediction fails. Do not search another lexicon/rack within this registration. Preserve the outcome and register a separate experiment before further fixture search.


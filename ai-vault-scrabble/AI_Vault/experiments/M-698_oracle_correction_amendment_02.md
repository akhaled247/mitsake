# M698 exact-oracle runner correction amendment 02

**Date:** 2026-11-17. **Timing:** during development-only feasibility, after amendment 01's focused tests and freeze, before any exact value was computed and before heldout seeds were invoked.

The corrected oracle runner reached initialization but raised `KeyError: lexicon_path`: amendment 01's freeze manifest omitted the lexicon path field present in the original freeze. No root was evaluated, and no exact value or hidden-world label was computed. This amendment makes the scorer read the unchanged lexicon path/hash from the original freeze while using amendment 01 for the current public policy and cohort linkage. It also separates the oracle execution-source freeze from the unchanged policy/cohort freeze so future generated public cohorts and SearchAgent actions retain their original, recorded provenance.

No algorithm, agent configuration, cohort, seed frame, minimum, metric, compute cap, interpretation, or promotion criterion changes. Development roots/actions remain feasibility-only. Focused parity tests must pass and the corrected oracle source must be frozen before resuming exact development evaluation or invoking heldout seeds.

# M692 preregistration amendment 04: isolated correctness fixtures

**Date:** 2026-11-16. **Timing:** Before source-frame reservation, collection, or scoring.

The focused serialization/schema tests instantiate deterministic `Game.new` fixtures with seeds 0, 1, and 2 solely to validate public-view roundtrip and hidden-field rejection. These are synthetic test fixtures, are excluded from M692's reserved source range 6920201-6920240, and produce no eligibility decisions, posterior predictions, or rack labels. No source-frame seed has been invoked. The experiment's sample, metrics, and gates are unchanged.

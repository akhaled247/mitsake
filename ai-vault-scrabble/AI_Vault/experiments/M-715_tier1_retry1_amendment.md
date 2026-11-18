# M715 Tier1 retry 1 amendment (2026-11-17)

The initial seed-free runtime probe executed on the first midgame fixture, which had 173 legal actions and therefore was outside the preregistered 12-40 legal-action cohort eligibility range. It passed opening-path legality, model finiteness, and a SearchAgent timing check, but did not test a qualifying target root; its artifact is preserved as `M-715_tier1_validation_attempt1.json`.

Retry 1 corrects only the fixture selector: it advances fresh deterministic seed-free SearchAgent-vs-Greedy games until finding a root satisfying the unchanged registered root eligibility criteria, then runs parity, model-feature, action legality, and runtime checks there. No M715 reserved seed or cohort was accessed, no model/criteria/threshold changed, and no outcome data exists. If no qualifying fixture appears within the fixed 20 seed-free fixtures, Tier1 fails closed.

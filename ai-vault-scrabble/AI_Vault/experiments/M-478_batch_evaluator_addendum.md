# M478 execution addendum: batched shared-rack scorer

The preregistered scalar evaluator exceeded the 900-second run cap twice without a complete result. Attempt 1 produced no saved rows; attempt 2 persisted the first four states and one reference vector for state 4, then stopped at the registered cap. Neither attempt's action-regret values were opened or used to revise the hypothesis.

Before another measured run, the same one-reply max-score legacy utility was implemented as a batched Rust call over multiple racks. It computes exactly `move.score + leave - mean(opponent_max_score)` for each candidate, which is the existing scalar formula. Focused parity tests compare batch and scalar rack scores and candidate utilities. Only evaluator dispatch and progress durability changed; cohort, seeds, arms, sample sizes, budgets, primary statistic, and interpretation limits remain as preregistered.

Retry 2 will run from scratch with the original deterministic M478 seed derivation and the original 900-second cap. The prior progress journal is preserved as an incomplete attempt, not merged into the retry. This avoids mixing old and new evaluator implementations in the registered result.

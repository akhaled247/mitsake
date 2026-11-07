# Session 165 — EX-272 preregistered

## EX-271 closed

EX-271 treatment was crushed at −46.4 (95% CI −102.82 to +10.02; rate .20), raised sample variance by 3.2% (ratio 1.0323), and used 18.9% more search compute than paired control. The control scored +7.4 (95% CI −63.82 to +78.62); paired delta was −53.8 (95% CI −151.81 to +44.21). All ten games were replayed and results are documented in [EX-271 results](experiments/EX-271_rack_point_control_variate_results.md). Retired conditional confirms `20265831-20265850` and guardrail `20265851-20265855` unused.

## M-296 / EX-272

Surveyed WU-UCT and its use of completed and in-flight sample counts in parallel search. Registered fresh paired screens `20265856-20265860`, conditional confirms `20265861-20265880`, and guardrail `20265881-20265885` before preregistration or implementation. Next fresh seed: `20265886`.

EX-272 preregisters dynamic four-worker root-candidate allocation with 8 initial visits/candidate, 768 total jobs, maximum 128 visits/candidate, and fixed exploration scale 26. The fixed parallel control uses 64 jobs per candidate and the same pre-sampled 128-world pools. No rack distribution, replies, utility, objective, candidate set, or total job budget changes. Correctness, compute, and deadline gates are in the [preregistration](experiments/EX-272_wu_uct_parallel_root_preregistration.md); mechanism sources are in the [M-296 survey](experiments/M-296_unobserved_parallel_root_survey.md).

M-296 is complete; M-297 is active. Rung 13 remains blocked and EX-182 remains the formal promotion court. No code changed in this slice; no commit.

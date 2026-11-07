# Session 162 — EX-270 crushed; compute gate failed

## Outcome

EX-270 tested four-worker parallel rollouts at 64 trials/candidate with exact candidate-board bingo/non-bingo rack strata. The treatment was crushed and failed its compute/deadline eligibility gate. No confirm, guardrail, adoption, champion change, or rung promotion.

| Arm | Mean spread | 95% CI | Score rate | Search compute |
|---|---:|---:|---:|---:|
| Treatment, board-bingo strata | −58.4 | −141.24..+24.44 | .20 (1–4) | 7,441.9ms/decision |
| Uniform-rack control | −108.8 | −227.68..+10.08 | .20 (1–4) | 2,895.1ms/decision |

Paired delta was +50.4 (95% CI −133.32..+234.12), diagnostic only because compute was not matched. Treatment had 55/60 cap hits, 39/60 decisions more than 100ms late, p99 15,194.7ms, 55 movegen deadline interruptions, 2,560 completed parallel jobs, and 62,848 depth-1 fallbacks. Control had 7/60 cap hits, 0/60 late decisions, and 60,005 completed jobs. The treatment's 7,441.9ms mean search time was 2.57× control.

## Verification

- Pre-change pytest: 503 passed, 1 skipped.
- Rust bingo sampling tests: 3 passed, including class balance/degenerate support, stable result order, fallback, hypergeometric weighting, and exhaustive tiny-bag expectation.
- Release extension build succeeded; focused combined-mode Rust/Python integration test passed.
- Post-change pytest: 504 passed, 1 skipped in 422.36s.
- Treatment replay: 119 turns across five games; replay mean absolute spread divergence 70.0, sign disagreement 2/5.
- Control replay: 120 turns across five games; replay mean absolute spread divergence 36.8, sign disagreement 1/5.
- Actual panel traces were used for loss patterns because replay diverged under the wall-clock-capped simulations.

## Artifacts and seeds

- Survey: `experiments/M-292_parallel_bingo_strata_survey.md`
- Preregistration: `experiments/EX-270_parallel_board_bingo_preregistration.md`
- Results: `experiments/EX-270_parallel_board_bingo_results.md`
- Treatment/control panel JSON and actual turn traces under `experiments/bench-external/` and `experiments/traces/`.
- Both screen arms `20265791-20265795` are consumed. Retire confirms `20265801-20265820` and guardrail `20265821-20265825` unused. Do not reassign them. Next fresh seed: `20265826`.

## Routing

M-293 is complete. M-294 is active: survey and preregister a new post-EX-239 mechanism from the external research ladder using fresh seeds. Do not repeat the expensive exact board-bingo sampler, increase its trial count, or retune the reserve. Continue under the owner-approved exploration policy; formal rung promotion remains frozen on EX-182. No commit.

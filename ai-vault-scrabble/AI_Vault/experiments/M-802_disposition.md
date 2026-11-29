# M802 disposition: common-horizon round-robin produced values on five positions

**Status:** preregistered 6/8 common-depth feasibility gate missed by one position. No strength claim or promotion.

## Correctness and execution

The Rust parity fixture passed for physical final-draw evaluation and common-horizon round-robin at depth three, for both duplicate+blank and all-distinct pools and two legal root candidates. A deterministic stop after a completed depth-one round returned exactly the same common-horizon vector as a max-depth-one run; no partial-round values were accepted. Maturin release build, Python preflight, and Rust-native opt-in route passed. The fresh fixed cohort captured 8/8 legal states and completed 16/16 paired decisions without runtime exceptions, candidate-support mismatch, illegal move, or tile-invariant failure.

## Results

- Treatment completed a common depth-one value vector for all four finalists and all 8 physical draw outcomes on 5/8 positions. It returned no vector on 3/8 before completing the first global horizon.
- The frozen gate required 6/8, so the mechanism feasibility gate failed. No pair completed full depth three on all finalist/world tasks; no depth-three action/value comparison was eligible.
- The world-major control completed no full candidate/world value vector on these states. Its per-call max-depth diagnostic is not a common-horizon estimate and is not compared with treatment values.
- All decisions hit the 6s cap. No Macondo, official seeds, competitive outcomes, or production defaults were involved.

## Interpretation and next experiment

Round-robin scheduling turns the previously discarded work into a coherent common-depth expected value on five positions, unlike M800/M801's all-or-nothing world-major evaluator. It missed its preregistered minimum and is not a promoted improvement. This result motivates one new recombination, not a seed extension: exact duplicate-face aggregation inside the common-horizon scheduler should reduce the number of tasks that must finish before a common horizon exists. Compare physical-world round-robin against the same scheduler with multiplicity-weighted face grouping on a fresh cohort. Preserve identical candidate support and common horizon; require exact weighted-value parity and tile invariants. M802 seeds are retired; do not tune or rerun them.

Reproduction: from repository root, run `mitsake/.venv/Scripts/python.exe mitsake/scripts/m802_common_horizon_world_round_robin.py --preflight`, then the same command without `--preflight`. The focused Rust parity/interruption fixture is `peg1_duplicate_draw_aggregation_preserves_exact_candidate_values`.

# M624 preregistration: move-stability power and compute savings

**Status:** preregistered before runner implementation and simulation. **Primary family:** Compute allocation / metareasoning; differs from M623 Evaluation/utility. **Secondary:** runtime/inference only. **Experiment type:** synthetic source-matched diagnostic, no engine-strength evidence.

## Hypothesis

Mitsake's existing opt-in `move_stability` rule will stop early on a meaningful share of independent bounded-return problems with a unique best arm, while keeping the probability of an incorrect early declaration below 5%. This tests its usefulness/power after M620's null-only calibration. No confidence threshold, schedule, or production behavior is changed.

## Frozen mechanism and comparison

Implement a Python simulator matching the existing Rust schedule exactly: 12 arms; 64 maximum samples per arm; 16 rounds of four new samples per arm; checks after each complete round starting at round 4; leader must match the current and previous two round leaders; arm means use all accumulated samples; unbiased per-arm sample variance; clear if leader-minus-runner gap is strictly greater than 1.96 times the independent-arm standard error; Rust-compatible last-arm tie-breaking. At stop, use the rule's leader. Without a stop, use the final-sample-mean leader after 64 samples/arm.

For each replicate, each arm's returns are IID bounded in [-1,+1] with two-point values +1 and -1. For unique-best gaps Δ in {0.25, 0.50, 1.00}, arm 0 has mean Δ and the other 11 arms have mean 0; probabilities are exactly P(+1)=(1+mean)/2. This provides small, medium, and maximal separations with a fixed bounded variance family. The baseline is fixed-budget best sample mean at 64 observations/arm from the same generated replicate.

Use 100,000 independent replicates per gap with deterministic seeds 62414001, 62414002, and 62414003, generated in fixed batches of 2,000. Preflight assertions cover tie behavior, minimum eligible round, deterministic repeatability, sample bounds, and the zero-gap source rule fixture. M620 outputs/seeds and M623 game data are not simulation inputs.

## Endpoints and gates

For each gap report: early-stop rate; mean samples/arm consumed; mean compute fraction versus 64; conditional wrong-leader rate among early stops and Wilson 95% interval; unconditional wrong-early-stop rate; overall wrong-final-selection rate (early stop or full-budget choice); fixed-budget wrong-selection rate and Wilson 95% interval; stop-round distribution. Monte Carlo intervals describe simulation precision only.

Registered usefulness gate: at least two of the three gaps must have (a) early-stop rate >=25%, (b) mean samples/arm <=48, and (c) Wilson 95% upper endpoint for the conditional wrong-leader rate among early stops <=5%. If the rule rarely stops, classify it as safe but not usefully power-positive on these laws. If conditional early-stop error upper bound exceeds 5% for any gap, record a calibration concern for that regime. No post-hoc gap or threshold changes.

## Falsification and limits

The usefulness hypothesis fails if fewer than two gap regimes meet all three registered conditions. Any error upper bound >5% identifies a regime requiring independent follow-up. Correct simulator behavior with low early-stop rates is a power/utility limitation, not a correctness failure. A pass demonstrates only behavior on the specified bounded IID family; it does not validate true Mitsake rollout distributions, correlated/common-random-number returns, or strength. No default, benchmark, or champion changes.

## Freeze and reproduction

Before the RNG starts, freeze this preregistration, source audit, simulator, `search.rs`, runtime/library versions, seed schedule, and the source-matched parity fixtures. Write the freeze before outcome generation; emit the full result only after all three gap runs complete. No engine seeds or external panel data are used.

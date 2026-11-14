# M480 preregistration: paired-world deadline containment

## Question and hypothesis

M479's paired posterior-world loop continued dispatching depth-1 fallback evaluations after the native deadline because its world-by-candidate loop did not stop at the cap. H480: checking the cap at shared-world boundaries and finishing at most the current world will reduce deadline overruns and fallback work while preserving equal observation counts for all root candidates within each admitted world.

## Treatment and control

- Control: the 25 paired-arm decisions already archived in the complete M479 raw JSON, produced by the frozen pre-fix implementation.
- Treatment: rerun those same five states and search seeds with `pair_trial_samples=true`, adding a cap check before each shared rack world and stopping after completing the current world when the cap is hit.
- Model, candidates, 48-trial allocation, 6,000ms whole-decision deadline, 250ms reserve, posterior settings, and candidate order are identical. The M479 paired observations are the fixed development baseline; this is a same-state/same-seed mechanism replay, not independent validation.

## Outcomes and falsifiers

Primary mechanism metrics: paired decision deadline overrun count/max, fallback trial count, full depth-2 trial count, and paired-minus-control wall time across the five states. Correctness requires legal moves, all candidates receiving equal numbers of complete or fallback observations per admitted shared world, valid posterior completion, and exact frozen candidate coverage.

H480 is supported only if treatment has fewer total fallback trials and strictly lower maximum overrun, with no candidate-coverage or legality failure. Falsify if fallback work does not decline, overrun worsens, or candidate samples become unbalanced. Record strength/regret values only descriptively; this mechanism test cannot validate CRN's decision-value hypothesis.

## Budget and analysis

Use one excluded treatment warmup/state and 5 measured treatment repetitions/state, with the exact search seeds recorded in M479. Hard cap: 900s total. Persist each decision before proceeding. Stop and archive partial results if the cap is reached; do not impute or complete missing repetitions. M476 states are development-only. Do not run a game-strength panel, tune deadline gates after observing results, change defaults, or promote from this experiment.

## Implementation boundary

The only production-source change is the opt-in paired-world loop's cap handling. Keep `pair_trial_samples` default false and preserve the independent sampler. Freeze the source, native release build, M479 inputs, and isolated pre-fix control artifact before measured pairs. Focused test/build work validates feasibility; the paired fixed-state screen tests the timing mechanism.

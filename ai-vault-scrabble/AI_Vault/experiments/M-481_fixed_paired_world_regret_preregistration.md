# M481 preregistration: regret comparison after paired-world cap repair

## Question and hypothesis

M479 did not provide a valid equal-budget CRN comparison: its paired sampler continued dispatching rack worlds after the deadline. M480 corrected the cap handling and confirmed balanced root coverage within completed worlds. H481: under the corrected paired-world loop and the same 6s decision deadline, common posterior rack worlds reduce one-reply posterior-reference root-action regret versus independent posterior draws on at least three of the five reused development states, with a negative equally weighted mean state-median delta.

## Frozen cohort and arms

- Use the same five public M476 control states, 64-particle posterior per state, 256 posterior-weighted and 256 public-uniform reference racks, candidate slate, and M479 search seeds. No hidden opponent rack is supplied.
- Control: independent posterior-world draws.
- Treatment: corrected paired posterior worlds, with the M480 cap-boundary behavior.
- Both arms: 48 trials, 6,000ms whole-decision deadline, 250ms reserve, same seed per pair, one warmup/state, five measured repetitions/state, alternating order. Evaluate each chosen move using the frozen M478 one-reply max-score reference.
- The source, compiled native extension, M476 inputs, M478 reference data/code, M479 preregistration/results, and M480 implementation/result must match the freeze before measured repetitions.

## Primary metric and decision rule

Primary: within each state, median treatment-minus-control posterior-reference regret over five repetitions, then the equally weighted mean of five state medians. Development signal requires a negative mean and lower treatment median regret in at least 3/5 states. Falsify if fewer than two states improve or the mean is nonnegative; otherwise inconclusive. Report uniform-reference regret, action changes, completed depth-2/fallback trials, wall time, and overruns as diagnostics.

## Validity and limits

Correctness requires all posterior updates to complete with 64 particles, legal moves in the frozen candidate set, identical reference values for both arms, and candidate evaluation counts balanced across admitted paired worlds. Any candidate coverage failure or >250ms differential in median full-decision compute invalidates the regret comparison and yields a feasibility failure, regardless of observed regret. M476 states are reused development data; no strength or promotion claim follows.

Hard total-run cap is 900s. Persist each pair. Stop and report partial coverage if the cap is reached; do not impute missing pairs or change thresholds. Do not alter production defaults.

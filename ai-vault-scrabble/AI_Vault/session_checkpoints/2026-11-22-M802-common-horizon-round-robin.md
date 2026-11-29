# Checkpoint: M802 common-horizon round-robin PEG

## Baseline and champion

Champion/defaults remain unchanged. M794 is the latest valid competitive development screen and did not pass strength gates. M795/M796 have no strategic inference after Modern Standby. This host remains unsuitable for long Macondo panels; fresh official seed 20297485 is unreserved.

## M802 implementation and findings

An opt-in Rust/Python `depth2_peg1_round_robin_worlds` route advances every finalist × physical-world task at the same horizon. It preserves values only after every task completes a round, then uses the last common vector if a later round is interrupted. Shared TT and duplicate grouping are disabled to isolate scheduling.

Verification: focused Rust parity test passed at depth three against the physical per-world evaluator for duplicate+blank and all-distinct pools, two legal candidates. A deterministic interruption between horizons preserved the completed depth-one vector; no mixed-depth vector was returned. Maturin release build, M802 preflight, and all 16 bounded calls succeeded.

M802 fresh local seeds 8020001-8020008: 8/8 positions, candidate support matched 8/8. Treatment reached common depth one over all four finalists and all eight physical draws on 5/8 states; 3/8 had no complete first horizon. The preregistered threshold was 6/8, so gate failed by one. All arms hit 6s; no full depth-three pair, no strength inference. Do not reuse/tune these seeds.

## Next registered direction

Recombine M801 exact face-multiplicity aggregation with M802 common-horizon scheduling. Compare physical-world round-robin to grouped weighted round-robin on a fresh cohort, no cross-world TT in either arm. Require exact aggregate-value parity on duplicates/blanks, common horizon across all finalists, and a predeclared fixed-budget feasibility gain. See M802 disposition and the next preregistration. Keep champion/defaults unchanged and competitive host unresolved.

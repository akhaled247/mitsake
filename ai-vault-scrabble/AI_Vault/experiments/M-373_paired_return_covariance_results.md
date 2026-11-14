# M-373 ? live paired-return covariance diagnostic

## Disposition

**DESIGN INFEASIBLE FOR HIDDEN-RACK VARIANCE; no covariance inference.** The frozen cohort completed and passed M-310, but all eight preregistered empty-bag roots had a fully determined opponent rack. The 64 generated ?worlds? were permutations of the same tile multiset. This leaves no latent rack variation for paired sampling to reduce. Do not interpret the zero empirical variance as a negative result about paired confidence sequences on nonempty-bag states.

## Cohort integrity

- 40/40 games completed on the reserved seeds `20266519-20266558`, balanced seats, against M-357 `macondo-simming`; no substitutions or retries.
- M-310 passed: 471 valid search turns, 471/471 unseen-multiset checks, no excluded games, and no privacy violations.
- Final spread was -22.1 with t 95% CI [-61.06, 16.86], score rate .325. These are descriptive properties of an observation cohort, not an engine strength comparison.
- Artifacts: panel `bench-external/M-373_paired_covariance_observation_20266519_40games.json`; trace `traces/M-373_paired_covariance_observation_20266519.jsonl`; integrity `bench-external/M-373_paired_covariance_integrity.json`; analysis `M-373_paired_return_covariance.json`.

## Root-level finding

Eight eligible roots completed (six with 12 candidates, one with 8, one with 10), each with 64 sampled worlds. For every root, sorting each sampled rack yielded exactly one unique multiset across all 64 worlds. Because the bag was empty, the public unseen multiset size equaled the opponent rack size, so sampling without replacement consumed every unseen tile. The remaining randomness was tile order, which does not change rack contents.

| Diagnostic | Result across 8 roots | Interpretation |
| --- | ---: | --- |
| Distinct opponent-rack multisets per root | 1 of 64 | No hidden-rack uncertainty |
| Candidate return variance | 0 for every candidate | World outcomes invariant |
| Paired-difference span | 0 for every candidate pair | No stochastic comparison |
| Positive covariance pair fraction | 0 | Covariance is undefined when both variances are zero |
| `Var(X_i-X_j)/(Var(X_i)+Var(X_j)) < 1` fraction | 0 | Ratio is undefined (serialized as null) |
| Root bootstrap interval | [0,0] | Arithmetic output only; not evidence for/against variance reduction |

The sampled racks differ in order but not tile composition. Candidate values differ across actions, but each action?s value is constant across worlds. Thus the frozen gate?s numerical summary is non-informative for its scientific question. Correct classification is **feasibility/design failure**, not falsification of the paired-covariance mechanism.

## Analyzer incident and correction

The first post-collection analyzer attempt failed before writing an artifact: its formatter iterated 12 candidate details even when the frozen `min(12, legal_count)` pool had fewer than 12. It also warned on an all-zero-variance case whose mean ratio is undefined. The formatter was corrected to use the actual candidate count and serialize an undefined mean as null. No metrics, roots, worlds, or sampling rules changed. The correction and both hashes are recorded in the preregistration. Corrected analyzer hash: `38E7355550163F8F19A08E979A7A219B07C7392E98AAACFEE3FED561FE791159`.

Input SHA-256 values are embedded in the JSON artifact. No candidate promotion, strength claim, production routing/default, champion, EX-182, or M-301 change.

## Research update

The earlier hypothesis assumed empty-bag racks retained hidden uncertainty. That assumption is false under public tile accounting: when the bag is empty, the opponent?s rack equals the public unseen multiset. A valid paired-world diagnostic must use roots with a nonempty bag and sample only the opponent rack from the larger unseen pool, leaving the remaining tiles as the draw bag. Preregister that as a new experiment before any new selection or analysis.

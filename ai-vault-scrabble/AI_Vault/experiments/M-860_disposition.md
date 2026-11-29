# M860 disposition

**Outcome: preregistered gate failed; exploratory diagnostic only.** The frozen implementation returned useful finite-game convergence data, but the required minimum paired effect at 4,096 trajectories was not met. Post-run review also identified omitted independent integrity references, so the full protocol is not confirmed.

## Findings

- Four focused tests passed; combined tests plus one frozen runner completed in 13.960 s under the 30 s cap. Frozen source hashes matched before launch. No retry occurred.
- At 16,384 trajectories, OOS exploitability was <=.05 in 16/16 streams, mean .02353, median .02254, maximum .04922; median target-policy absolute error was .00908.
- At 4,096, OOS mean exploitability .04376 versus .05997 for untargeted outcome sampling. Paired mean reduction .01621, below the registered .05 minimum. The frozen one-sided 95% bootstrap lower bound was .00378, above zero. Since both criteria were required, the efficacy gate failed.
- At 16,384, untargeted control mean exploitability was .02744 versus OOS .02353, with overlapping stream outcomes; the OOS advantage was not universal or uniformly larger at higher budget.
- Maximum reported importance weight was 9.8522. This is descriptive for the sampled histories and is not evidence of Scrabble practicality.

## Integrity audit

The exact payoff/exploitability evaluator is independent of the OOS implementation, and the regret-estimator test agrees with hand-derived exact counterfactual regret values. However, the preregistered independent enumeration of every proposal/mixture history probability was not implemented: the test consumes `full` and `target` probabilities produced by the treatment helper. A separate full-tree CFR implementation was also absent. Those registered checks were therefore not established. Preserve the runner's measurements as exploratory diagnostic evidence, not as a Tier-1 mechanism pass. Do not amend and replay the same streams.

## Interpretation

This does not falsify OOS generally. It shows that the fixed target-biased sampler reduced average exploitability on this tiny witness at 4,096 trajectories, but by less than the registered practical threshold; its high-budget absolute gate passed. The evidence cannot establish statistical transfer, opponent robustness, or Scrabble strength. The source coverage defect is an implementation/verification shortfall, not evidence against the mathematical OOS hypothesis.

## Routing

Retain the prototype only as an archived research artifact. Do not port, promote, or change defaults. Avoid another run on these streams or a post-hoc threshold change. Rotate away from Search for the next slate and require independent proposal-probability and reference-solver code paths to be explicitly frozen before execution. M794 remains the latest valid competitive screen; champion remains `champion-guarded-legacy-depth1`.

Artifacts: `M-860_results.md`, `M-860_results.json`, `M-860_oos_source_freeze_v01.md`, preregistration, and captured outputs under `children/M-860/`.

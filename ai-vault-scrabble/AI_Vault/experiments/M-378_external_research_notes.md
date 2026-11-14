# M-378 external research notes

## Mechanism sources

### Görder & Kolonko (2014), ranking and selection with common random numbers

- Source: https://arxiv.org/abs/1410.6782
- Mechanism: Bayesian sequential ranking of candidate systems with a multivariate-normal posterior whose covariance includes dependence from common random inputs.
- Assumptions/limits: joint Gaussian observation model; simulations are treated as correlated across systems. Not a Scrabble result and no guarantee transfers to Mitsake's bounded, discrete, nonstationary game transitions.
- Transfer: estimate and exploit candidate differences under shared rack/draw worlds; validate chosen action on independent holdout worlds. M-377 does this without importing the Bayesian estimator.
- Small experiment: evaluate identical candidate sets under common worlds and independent worlds, then compare held-out regret. M-377 completed that experiment and met its preregistered primary threshold.
- Falsifiable prediction: shared-world sequential allocation will reduce actual game loss/spread at the same fixed per-decision budget. M-378 is the test.
- License/provenance: paper concept only; no source code or text copied.

### Wright & Ramsay (1979), effectiveness of common random numbers

- Source: https://doi.org/10.1287/mnsc.25.7.649
- Mechanism: CRN reduces variance of paired performance differences when the induced covariance is positive; the paper also gives cases where induced negative correlation increases variance and discusses stream design.
- Assumptions/limits: simulation comparison setting; CRN is not universally beneficial.
- Transfer: measure covariance and candidate-selection outcomes empirically rather than assuming pairing helps. M-376 showed positive return covariance; M-377 showed lower held-out regret in its preregistered comparison.
- Small experiment: use fresh common worlds for active candidates and independent worlds for a control/holdout. Completed in M-377.
- Falsifiable prediction: this sampled-world benefit will transfer to online scoring against Macondo at equal completed evaluation counts.
- License/provenance: paper concept only; no source code copied.

### Macondo search architecture documentation

- Source: https://domino14.github.io/macondo/howitworks.html
- Mechanism: generate legal moves, rank by static equity, then simulate a promising subset; search includes shallow endgame minimax and greedy leaf completion.
- Assumptions/limits: documents Macondo's own system, not a comparative strength claim. It describes the broad generate/rank/simulate pattern used by modern engines.
- Transfer: focus on allocating simulations across a fixed legal root candidate set while preserving legality and the ordinary root evaluator. No proprietary implementation details are required.
- Small experiment: compare equal budget allocation policies on the same legal candidate lists and Macondo opponent.
- Falsifiable prediction: paired sequential allocation improves final spread without extra compute; test in M-378.
- License/provenance: documentation reviewed; no Macondo code copied. The new implementation remains Rust-native Mitsake code.

## Local implementation/history transfer

- `mitsake/scrabble_native/src/search.rs` already contains a legacy opt-in sequential-halving branch that samples one rack world for all active candidates each round, but uses a fixed number of rounds per stage. It is retained unchanged.
- `mitsake/scrabble_engine/agents.py` already enforces isolated allocator court combinations. M-378 will add an opt-in allocator string with a narrow 12-candidate, 8-trial, depth-2 configuration gate.
- EX-209 used the legacy branch and did not clear its confirm: the 10-game result was −15.7 spread (95% CI [−68.5,+37.1]) and highlighted time-budget nondeterminism in both agents. This is evidence against claiming that the prior opt-in alone improved strength, not a test of M-377's equal-budget stage schedule.
- M-377 makes the next intervention materially different: exact 96-call budget at the EX-182 candidate/trial count, and a revised equal-stage allocation [2,4,8,12] rather than four fixed rounds. No EX-209 seeds or outcomes are reused for tuning.

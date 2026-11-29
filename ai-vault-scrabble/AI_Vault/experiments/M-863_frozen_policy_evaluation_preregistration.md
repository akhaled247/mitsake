# M863 preregistration: independent evaluation of frozen continuation policies

**Primary family:** Evaluation, utility, and learned value or policy models. **Stage:** isolated synthetic mechanism screen. No Scrabble positions, lexicon, game seeds, engine integration, Macondo evaluation, or strength claim.

## Hypothesis

When a root action's continuation policy is selected by maximizing noisy estimates over several candidate policies, estimating that selected policy on independent outcomes will reduce selected-policy value estimation error versus reusing the selection outcomes. This follows the selection/evaluation separation in Double Q-learning, but the effect at equal total evaluation calls and on a root recommendation is uncertain. The treatment may increase decision regret because it halves selection samples.

## Frozen finite problem and independent oracle

There are two root actions and three fixed continuation policies per root. Exact means are:

| Root | Continuation means | Exact best continuation / root value |
|---|---|---|
| A | 0.60, 0.55, 0.50 | 0 / 0.60 |
| B | 0.58, 0.57, 0.56 | 0 / 0.58 |

Each sample is `mean + Normal(0, 0.50^2)`. The independent oracle is the table above; it imports no treatment sampling or selection code. For a selected `(root, continuation)` pair, true value is looked up directly. The 0.02 best-root margin makes the decision diagnostic intentionally difficult.

## Treatment and comparator; equal work

Each arm receives 120 observations per root (240 total per stream).

- **Same-sample max (control):** 40 samples for each of the three continuation policies; select the largest sample mean and report that same mean as its value estimate.
- **Freeze then evaluate (treatment):** 20 independent training samples for each continuation policy; freeze the policy with the largest training mean; use 60 fresh, independent evaluation samples of only that frozen policy. Select the root with the larger held-out estimate.

The treatment's evaluation samples are disjoint from its policy-selection samples. A stream constructs potential Normal samples once per `(root, policy, index)`; methods use only their registered index ranges. Paired streams use the same potential sample tensor. Ties resolve by table order. No adaptivity, early stopping, parameter search, or post-hoc scenario selection.

## Frozen data and analysis

- Development streams: 8630001-8630128; held-out confirmation streams: 8630129-8630640 (512 streams). These are synthetic RNG labels, not game seeds. The runner executes only the confirmation block once; discovery labels remain unused for future mechanism follow-up.
- Compute cap: exactly 240 Normal observations per arm/stream; one bounded local run, 30-second parent timeout.
- Primary metric: per-stream absolute error between the reported value and the exact mean of the selected frozen continuation policy. Primary contrast is control error minus treatment error (positive favors treatment).
- Primary pass gate: confirmation mean reduction at least 0.02 utility units and paired percentile-bootstrap one-sided 95% lower bound greater than zero (20,000 resamples, frozen bootstrap RNG seed 86308600).
- Separate decision metric: regret of the chosen root against exact best root value 0.60. Report paired mean and its interval; it is diagnostic and cannot be merged with the primary estimator gate. If treatment regret is worse, record that as a transfer warning even if the estimator gate passes.
- Also report signed bias, RMSE, selected policy/root frequencies, per-arm calls, wall time, and exact input/source hashes.

## Falsification and limitations

The mechanism gate fails if value-error reduction misses either numerical threshold, any arm uses overlapping selection/evaluation indices, the oracle does not match its independent table, or work differs. A pass means only that splitting reduced value-estimation error in this one stationary Gaussian policy-selection witness. It does not establish lower decision regret, validity for adaptive nonstationary POMCP trees, any Scrabble transfer, or playing strength. No retuning/replay on confirmation streams. Any follow-up needs a new family slate and fresh data.

## Prior evidence and provenance

M861 noisy POMCP returned SAMPLE mean 0.65136 vs exact 0.70 with variable root visits; this motivated the question but its streams and game are not reused. M827/M828 studied cross-fitted feature control variates; M828 worsened aggregate contrast MSE by 8.42% on six roots. M863 changes the causal mechanism: it freezes a selected continuation policy and evaluates it independently, with no feature regression/control variate. That negative result remains adverse prior evidence.

Sources: van Hasselt, *Double Q-learning* (NeurIPS 2010), https://papers.neurips.cc/paper_files/paper/2010/file/091d584fced301b442654dd8c23b3fc9-Paper.pdf; Dwork et al., *Generalization in Adaptive Data Analysis and Holdout Reuse* (NeurIPS 2015), https://proceedings.neurips.cc/paper_files/paper/2015/file/bad5f33780c42f2588878a9d07405083-Paper.pdf. No source code is copied.

## Freeze-first execution

Implement isolated `m863_frozen_eval.py`, a runner, and focused tests. Include an independent table/oracle and explicit index-disjointness assertions. Freeze this preregistration, slate, implementation, runner, tests, interpreter (`mitsake/.venv/Scripts/python.exe`), exact commands, SHA-256 hashes, and timeout before running tests or runner. First run focused tests; only on full pass run the single confirmation runner once. Preserve any pre-run failure; no implementation retry under the same registration.

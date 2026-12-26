# First-principles mathematical reformulation

Use when a consequential proposal needs explicit reasoning beyond a routine
engineering change. Require explicit variables, assumptions, objective,
constraints, derivations, and independently checkable predictions; validate with
existing reliability protocols. Do not demand long derivations for routine edits.

## Structured proposal contract

Validate a JSON proposal with:

```powershell
mitsake\.venv\Scripts\python.exe docs\research\discovery\tools\discovery_tools.py validate-proposal --file proposal.json --require-transfer
```

Required top-level fields: `id`, `focal_question`, `problem`, `representation`,
`assumptions`, `variables`, `objective`, `constraints`, `derivation`,
`prediction`, `falsification_experiment` (`change`, `metric`, `criterion`,
`budget`), `alternatives` (≥2 competing explanations/approaches), `evidence_needed`.
For cross-domain ideas include `transfer` with all 10 fields from
`cross-domain-transfer.md`.

## Representations to consider

- **Belief state:** b_t(s) = P(hidden state s | public history h_t). Update after
  public observations; action selection optimizes expected utility over b_t.
- **POMDP / sequential decision:** state s, action a, transition, observation,
  payoff/utility, discount or horizon; distinguish physical hidden state from
  opponent's policy/internal information.
- **Expected utility / match points:** choose a maximizing E[U(a,h)] under a
  specified utility (win/draw/loss, spread, risk-sensitive CVaR). State the
  utility explicitly; mean score is not automatically match points.
- **Bayesian posterior:** prior, likelihood of observed plays conditional on
  public history, normalizing evidence; test calibration and decision value
  separately.
- **Conditional sampling / determinization:** sample hidden worlds consistent
  with public information; separate world generation from action evaluation.
  Check for strategy fusion and non-locality.
- **Value of information:** EVSI = E_z[max_a E[U | z,a]] - max_a E[U | a];
  compare against sampling/time cost. Use `discovery_tools.py evsi` for finite
  exact models.
- **Compute budget allocation:** choose how many simulations/evaluations to
  allocate to each root candidate under a hard deadline; account for correlated
  variances and existing samples. Test equal measured work, not equal nominal
  trials.
- **Variance reduction:** paired sampling/common random numbers reduce variance
  of differences, not bias; verify alignment of random inputs and decision-level
  benefit.
- **Risk-sensitive optimization:** CVaR/lower-tail mean at a declared alpha;
  use `discovery_tools.py ev`; compare with EV-best and heldout utility.
- **Approximation/bounds:** bounds, dominance pruning, admissibility, exact
  feasibility conditions; an approximate score is not a proof unless bounds are
  stated and verified.
- **Combinatorial enumeration:** exact small-state enumeration to create
  independent oracles; track physical-subset constraints and tie handling.
- **Statistical learning:** define loss/label distribution, train/validation/
  test split by independent clusters, leakage audit, calibration, and decision
  impact—not only predictive accuracy.

## Validation checklist

- [ ] Variables and units defined; no hidden use of unknown rack/bag state.
- [ ] Assumptions stated where the model could be wrong.
- [ ] Objective/utility matches the registered competitive metric.
- [ ] Constraints include legality, clock, information-set, compute limits.
- [ ] Derivation has an independently checkable prediction (numeric if possible).
- [ ] Exact tool/test used where feasible (`bayes`, `ev`, `evsi`, SymPy, small
      brute-force oracle); record command/output path.
- [ ] Cheapest falsification can fail; threshold and budget numeric; no post-hoc
      threshold changes.
- [ ] Limitations and alternative explanations listed; no strength claim before
      independent validation.

## Common failure modes

- Treating a hidden-information position as a perfect-information minimax tree.
- Optimizing a proxy (depth, trials, throughput, regret proxy) without a
  registered bridge to playing strength.
- Assuming variance reduction removes model bias.
- Fitting/calibrating on the same cohort used to evaluate decisions.
- Using an LLM/API for bulk candidate evaluation when a cheap local evaluator
  exists, or paying inference allowance for routine arithmetic.
- Claiming mathematical proof from Monte Carlo simulation or `n` small roots.

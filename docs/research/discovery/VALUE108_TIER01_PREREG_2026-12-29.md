# VALUE-108 selective-retention correction: Tier 0/1 screening preregistration (tiered protocol)

**Stage:** TASK.md §2a tiered adaptive protocol. Prior screen
(`VALUE108_SELECTIVE_2026-12-28.md`; absolute policy-value bias reduction
−12.11% FAIL vs 20% gate, transfer F 0.852 FAIL, ESS 0.751 PASS) is
diagnostic evidence only. Frozen before Tier 0/1 outcomes on fresh seeds.
No Tier 2 panel unless the predeclared promotion rule below fires; no
integration/default change at Tier 0/1.

## Candidate (frozen)

Guard-feasible top-six argmax of frozen corrected action value: mean of
the four cross-fitted fold Q ridges plus the logged-1/p weighted residual
ridge on 12 A101 choice-time features (screen-tool semantics; deterministic
features, no selection worlds). Weights
`VALUE108_SELECTIVE_WEIGHTS_2026-12-28.json`, sha256 verified against
`VALUE108_MODEL_FREEZE_2026-12-28.json` (selective ESS fraction 0.7511
recorded descriptively from the frozen training). **Frozen control
selector:** argmax of the regression-alone uniform-block ridge. Native
comparator: frozen champion depth-1 court.

## Tier 0 — feasibility/activation (fast, non-strength)

On the Tier 1 roots: valid-root yield, selection completion, switch rate
vs native, and selection-phase wall time (action-feature + prediction
argmax only, excluding native choice and evaluation). **Pass requires:**
120 valid roots in band; activation 100%; switch rate >= 1%; mean
selection <= 2000 ms/root AND roots with selection > 4500 ms <= 5%.
Tier 0 failure stops as `blocked`.

## Tier 1 — bounded screening (fresh independent sample)

- Roots: first 120 valid in `1860000001-1860000300` (static prefixes
  plies cycling `(3,5,7,9,11,13)`; bag>=20, opponent rack>0, >=2
  guard-feasible top-six plays).
- Evaluation worlds 16/root `1860100001 + root_index*16 + w` (all support
  actions, static continuation to terminal; per-root policy-value bias =
  |selected predicted value − selected action eval mean spread| for each
  selector); native seeds `1860200001 + root_index`; bootstrap seed
  `1860300001` (20,000 resamples). No separate calibration games: the
  bias endpoint is measured on the policy roots themselves (the prior
  screen's holdout construction).
- Endpoints: absolute policy-value bias delta (candidate−control, lower
  better) mean and lower-quartile delta; delta spread candidate−native
  and candidate−control; delta MP candidate−native; top-choice regret
  delta candidate−control (lower better) mean and lower-quartile delta.
  Transfer F (control/candidate selected-action MSE ratio) and ESS
  fraction recorded descriptively. MEMEs: **+2.0 spread vs native**,
  **> 0 spread vs control**, **> 0 MP vs native**.

### Predeclared Tier 1 decision rule (only reached if Tier 0 passes)

- **Promote to Tier 2** only if ALL hold: bias-delta mean < 0; delta
  spread vs native mean >= +2.0; delta spread vs control mean > 0; delta
  MP vs native mean > 0; regret-delta mean <= 0 AND lower-quartile regret
  delta <= 0.
- **Prune (Tier 1 futility/harm stop)** if EITHER: bias-delta 95% CI lower
  > 0; OR delta spread vs native 95% CI upper < +2.0; OR delta spread vs
  control 95% CI upper < 0; OR delta MP vs native 95% CI upper < 0; OR
  regret-delta mean 95% CI lower > 0.
- Otherwise **inconclusive**: stop the branch without Tier 2 (no strength
  claim either way; a targeted fix would be a new node).

Tier 1 is a selection screen, not a confirmation test: no CI-lower->0
promotion requirement, and no `success`/strength `fail` claim from
Tier 1. Promoted nodes require the separate Tier 2 preregistration/panel.

Seed bands exact-boundary checked before prereg: 0 collisions in the
standalone-seed corpus and 0 ripgrep hits across `docs`, `mitsake`,
`ai-vault-scrabble`, `observability`.

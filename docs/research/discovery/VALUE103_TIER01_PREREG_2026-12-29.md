# VALUE-103 remaining-margin quantiles: Tier 0/1 screening preregistration (tiered protocol)

**Stage:** TASK.md §2a tiered adaptive protocol. Prior screen
(`VALUE103_QUANTILE_2026-12-28.md`; CRPS FAIL, transfer F FAIL, policy
root band insufficient at 44/80) is diagnostic evidence only. Frozen
before Tier 0/1 outcomes on fresh seeds. No Tier 2 panel unless the
predeclared promotion rule below fires; no integration/default change at
Tier 0/1.

## Candidate (frozen)

Guard-feasible top-six argmax of mean quantile utility over 12 common
coherent public selection worlds (unknown refill drawn inside each world,
max-score reply, no realized-rack substitution), where utility integrates
the frozen monotone remaining-margin quantile forecasts (taus
{0.10,0.25,0.50,0.75,0.90}, sorted) across the winning threshold with
half tie credit, `mean(sigmoid(q_final/10))` (screen-tool semantics).
Candidate features: the 13 A103 public/own-rack post-reply features plus
open-lane count (`min(1, lane_count/30)`) and `leave_value/50 * lane`.
Weights `VALUE103_QUANTILE_WEIGHTS_2026-12-28.json`, sha256 verified
against `VALUE103_MODEL_FREEZE_2026-12-28.json`. **Frozen control
selector:** same support/worlds with the 13-feature quantile model
without the lane signal. Native comparator: frozen champion depth-1
court.

## Tier 0 — feasibility/activation (fast, non-strength)

On the Tier 1 roots: valid-root yield, selection completion, switch rate
vs native, and selection-phase wall time (selection-values computation
only, excluding native choice and evaluation; 4 pool workers as in the
prior screen). **Pass requires:** 120 valid roots in band; activation
100%; switch rate >= 1%; mean selection <= 2000 ms/root AND roots with
selection > 4500 ms <= 5%. Tier 0 failure stops as `blocked`.

## Tier 1 — bounded screening (fresh independent sample)

- Roots: first 120 valid in `1835000001-1835000300` (static prefixes
  plies cycling `(3,5,7,9,11,13)`; bag>=20, opponent rack>0, >=2
  guard-feasible top-six plays). The scan band is wider than the prior
  screen's exact-size band, whose 55% valid yield left the policy stage
  unevaluated; the wider scan is predeclared here, before outcomes.
- Calibration: 120 fresh static-equity games `1835100001-1835100120`
  (history>=2, bag>=8 states, both actor perspectives); per-game CRPS
  proxy delta (candidate − 13-feature baseline, twice mean pinball across
  taus, equal game weighting) with paired bootstrap (20,000 resamples,
  seed `1835500001`); relative reductions vs baseline and vs common-shape
  shifted-mean baseline and transfer F recorded descriptively.
- Selection worlds 12/root `1835200001 + root_index*12 + w`; evaluation
  worlds 16/root `1835300001 + root_index*16 + w` (all support actions,
  static continuation to terminal); native seeds `1835400001 +
  root_index`.
- Endpoints: CRPS delta (candidate−baseline, lower better); delta spread
  candidate−native and candidate−baseline(control); delta MP
  candidate−native; top-choice regret delta candidate−baseline (lower
  better) mean and lower-quartile delta. MEMEs: **+2.0 spread vs
  native**, **> 0 spread vs baseline control**, **> 0 MP vs native**.

### Predeclared Tier 1 decision rule (only reached if Tier 0 passes)

- **Promote to Tier 2** only if ALL hold: CRPS delta mean < 0; delta
  spread vs native mean >= +2.0; delta spread vs baseline mean > 0; delta
  MP vs native mean > 0; regret-delta mean <= 0 AND lower-quartile regret
  delta <= 0.
- **Prune (Tier 1 futility/harm stop)** if EITHER: CRPS delta 95% CI
  lower > 0; OR delta spread vs native 95% CI upper < +2.0; OR delta
  spread vs baseline 95% CI upper < 0; OR delta MP vs native 95% CI upper
  < 0; OR regret-delta mean 95% CI lower > 0.
- Otherwise **inconclusive**: stop the branch without Tier 2 (no strength
  claim either way; a targeted fix would be a new node).

Tier 1 is a selection screen, not a confirmation test: no CI-lower->0
promotion requirement, and no `success`/strength `fail` claim from
Tier 1. Promoted nodes require the separate Tier 2 preregistration/panel.

Seed bands exact-boundary checked before prereg: 0 collisions in the
standalone-seed corpus and 0 ripgrep hits across `docs`, `mitsake`,
`ai-vault-scrabble`, `observability`.

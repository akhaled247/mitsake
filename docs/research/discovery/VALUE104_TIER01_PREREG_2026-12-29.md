# VALUE-104 delayed-return attribution: Tier 0/1 screening preregistration (tiered protocol)

**Stage:** TASK.md §2a tiered adaptive protocol. Prior screen
(`VALUE104_OPTION_2026-12-28.md`; all prediction gates FAIL, policy stage
not run) is diagnostic evidence only. Frozen before Tier 0/1 outcomes on
fresh seeds. No Tier 2 panel unless the predeclared promotion rule below
fires; no integration/default change at Tier 0/1.

## Candidate (frozen)

Guard-feasible top-six argmax of mean frozen bootstrap afterstate value
`V_boot(s) = phi(s) . w_td` over 12 common coherent public selection
worlds after candidate play, simulated refill, and max-score opponent
reply (terminal worlds settle once with final spread; screen-tool
semantics). Weights `VALUE104_OPTION_WEIGHTS_2026-12-28.json`, sha256 and
all weight blocks verified against `VALUE104_MODEL_FREEZE_2026-12-28.json`.
**Frozen control selector:** same support/worlds ranking by the one-step
extrapolation `3 * (w_step . [1, phi(s)])` (terminal worlds settle with
final spread identically) — the without-delayed-signal ablation. Native
comparator: frozen champion depth-1 court.

## Tier 0 — feasibility/activation (fast, non-strength)

On the Tier 1 roots: valid-root yield, selection completion, switch rate
vs native, and selection-phase wall time (selection-values computation
only, excluding native choice and evaluation; 4 pool workers as in the
prior screen). **Pass requires:** 120 valid roots in band; activation
100%; switch rate >= 1%; mean selection <= 2000 ms/root AND roots with
selection > 4500 ms <= 5%. Tier 0 failure stops as `blocked`.

## Tier 1 — bounded screening (fresh independent sample)

- Roots: first 120 valid in `1840000001-1840000300` (static prefixes
  plies cycling `(3,5,7,9,11,13)`; bag>=20, opponent rack>0, >=2
  guard-feasible top-six plays).
- Calibration: 120 fresh static-equity games `1840100001-1840100120` and
  120 fresh native-best-play games `1840100121-1840100240` (both seats
  static/native respectively); at actor states (history>=2, bag>=8)
  evaluate three-turn net-margin-change predictions (candidate bootstrap
  target model vs `3 *` one-step model) against actual three-turn net
  change under each continuation policy. Per-(policy,game) squared-error
  delta (candidate − control) averaged over clusters; paired bootstrap
  (20,000 resamples, seed `1840500001`). Per-policy RMSEs/relative
  reductions, TD final-spread MSE delta vs current-margin control, and
  transfer F recorded descriptively.
- Selection worlds 12/root `1840200001 + root_index*12 + w`; evaluation
  worlds 16/root `1840300001 + root_index*16 + w` (all support actions,
  static continuation to terminal); native seeds `1840400001 +
  root_index`.
- Endpoints: three-turn squared-error delta (candidate−control, lower
  better); delta spread candidate−native and candidate−one-step(control);
  delta MP candidate−native; top-choice regret delta
  candidate−control (lower better) mean and lower-quartile delta.
  MEMEs: **+2.0 spread vs native**, **> 0 spread vs one-step control**,
  **> 0 MP vs native**.

### Predeclared Tier 1 decision rule (only reached if Tier 0 passes)

- **Promote to Tier 2** only if ALL hold: three-turn SE delta mean < 0;
  delta spread vs native mean >= +2.0; delta spread vs control mean > 0;
  delta MP vs native mean > 0; regret-delta mean <= 0 AND lower-quartile
  regret delta <= 0.
- **Prune (Tier 1 futility/harm stop)** if EITHER: three-turn SE delta
  95% CI lower > 0; OR delta spread vs native 95% CI upper < +2.0; OR
  delta spread vs control 95% CI upper < 0; OR delta MP vs native 95% CI
  upper < 0; OR regret-delta mean 95% CI lower > 0.
- Otherwise **inconclusive**: stop the branch without Tier 2 (no strength
  claim either way; a targeted fix would be a new node).

Tier 1 is a selection screen, not a confirmation test: no CI-lower->0
promotion requirement, and no `success`/strength `fail` claim from
Tier 1. Promoted nodes require the separate Tier 2 preregistration/panel.

Seed bands exact-boundary checked before prereg: 0 collisions in the
standalone-seed corpus and 0 ripgrep hits across `docs`, `mitsake`,
`ai-vault-scrabble`, `observability`.

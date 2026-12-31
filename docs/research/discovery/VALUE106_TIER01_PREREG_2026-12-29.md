# VALUE-106 separate gross heads: Tier 0/1 screening preregistration (tiered protocol)

**Stage:** TASK.md §2a tiered adaptive protocol. Prior screen
(`VALUE106_GROSS_2026-12-28.md`; own-gross reduction PASS, opponent-gross
reduction 0.987% FAIL vs 2% gate, net MAE/F PASS) is diagnostic evidence
only. Frozen before Tier 0/1 outcomes on fresh seeds. No Tier 2 panel
unless the predeclared promotion rule below fires; no
integration/default change at Tier 0/1.

## Candidate (frozen)

Guard-feasible top-six argmax of mean differenced gross-head prediction
`pred_own_gross − pred_opp_gross` over 12 common coherent public selection
worlds (unknown refill drawn inside each world, max-score reply, no
realized-rack substitution; terminal worlds settle with final spread),
where each head is a frozen ridge (alpha=10) on the 13 A103 post-reply
features predicting next-two-turn gross points (screen-tool semantics).
Weights `VALUE106_GROSS_WEIGHTS_2026-12-28.json`, sha256 verified against
`VALUE106_MODEL_FREEZE_2026-12-28.json`. **Frozen control selector:** same
support/worlds ranking by the single net ridge head on base features plus
their squares (equal 28-parameter budget). Native comparator: frozen
champion depth-1 court.

## Tier 0 — feasibility/activation (fast, non-strength)

On the Tier 1 roots: valid-root yield, selection completion, switch rate
vs native, and selection-phase wall time (selection-values computation
only, excluding native choice and evaluation; 4 pool workers as in the
prior screen). **Pass requires:** 120 valid roots in band; activation
100%; switch rate >= 1%; mean selection <= 2000 ms/root AND roots with
selection > 4500 ms <= 5%. Tier 0 failure stops as `blocked`.

## Tier 1 — bounded screening (fresh independent sample)

- Roots: first 120 valid in `1850000001-1850000300` (static prefixes
  plies cycling `(3,5,7,9,11,13)`; bag>=20, opponent rack>0, >=2
  guard-feasible top-six plays).
- Calibration: 120 fresh static-equity games `1850100001-1850100120`
  (history>=2, bag>=8 states); per-game net MAE delta (separate-heads
  candidate − single-net control, equal game weighting) with paired
  bootstrap (20,000 resamples, seed `1850500001`). Own/opponent gross MAE
  reductions vs training-mean baseline and transfer F (control net
  MSE / candidate net MSE) recorded descriptively.
- Selection worlds 12/root `1850200001 + root_index*12 + w`; evaluation
  worlds 16/root `1850300001 + root_index*16 + w` (all support actions,
  static continuation to terminal); native seeds `1850400001 +
  root_index`.
- Endpoints: net MAE delta (candidate−control, lower better); delta
  spread candidate−native and candidate−control; delta MP
  candidate−native; top-choice regret delta candidate−control (lower
  better) mean and lower-quartile delta. MEMEs: **+2.0 spread vs native**,
  **> 0 spread vs control**, **> 0 MP vs native**.

### Predeclared Tier 1 decision rule (only reached if Tier 0 passes)

- **Promote to Tier 2** only if ALL hold: net MAE delta mean < 0; delta
  spread vs native mean >= +2.0; delta spread vs control mean > 0; delta
  MP vs native mean > 0; regret-delta mean <= 0 AND lower-quartile regret
  delta <= 0.
- **Prune (Tier 1 futility/harm stop)** if EITHER: net MAE delta 95% CI
  lower > 0; OR delta spread vs native 95% CI upper < +2.0; OR delta
  spread vs control 95% CI upper < 0; OR delta MP vs native 95% CI upper
  < 0; OR regret-delta mean 95% CI lower > 0.
- Otherwise **inconclusive**: stop the branch without Tier 2 (no strength
  claim either way; a targeted fix would be a new node).

Tier 1 is a selection screen, not a confirmation test: no CI-lower->0
promotion requirement, and no `success`/strength `fail` claim from
Tier 1. Promoted nodes require the separate Tier 2 preregistration/panel.

Seed bands exact-boundary checked before prereg: 0 collisions in the
standalone-seed corpus and 0 ripgrep hits across `docs`, `mitsake`,
`ai-vault-scrabble`, `observability`.

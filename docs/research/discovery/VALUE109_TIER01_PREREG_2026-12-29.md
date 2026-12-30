# VALUE-109 two-round event hazards: Tier 0/1 screening preregistration (tiered protocol)

**Stage:** TASK.md §2a tiered adaptive protocol. Prior screen
(`VALUE109_EVENT_2026-12-28.md`; calibration gates PASS strongly, policy
spread gates FAIL) is diagnostic evidence only. Frozen before Tier 0/1
outcomes on fresh seeds. No Tier 2 panel unless the predeclared promotion
rule below fires; no integration/default change at Tier 0/1.

## Candidate (frozen)

Guard-feasible top-six argmax over 12 common coherent public selection
worlds of `immediate_score − reply_score + EV2`, where `EV2` differences
own/rival two-round expected scores from four frozen 3-class
{sub15, ordinary, bingo} multinomial-logistic event models on 13
post-reply features with position/class prices; terminal worlds settle
with actual differential (screen-tool semantics). Weights
`VALUE109_EVENT_WEIGHTS_2026-12-28.json`, sha256 verified against
`VALUE109_MODEL_FREEZE_2026-12-28.json`. **Frozen control:** guard-feasible
static-equity top. Native comparator: frozen champion depth-1 court.

## Tier 0 — feasibility/activation (fast, non-strength)

On the Tier 1 roots: valid-root yield, selection completion, switch rate
vs native, and selection-phase wall time (selection-worlds pricing loop
only, excluding equity computation, native choice and evaluation; 4 pool
workers). **Pass requires:** 120 valid roots in band; activation 100%;
switch rate >= 1%; mean selection <= 2000 ms/root AND roots with
selection > 4500 ms <= 5%. Tier 0 failure stops as `blocked`. (The prior
screen's 4.28 s/root figure included evaluation; this preregistration
measures the pricing loop only, as in the other Tier 0/1 screens.)

## Tier 1 — bounded screening (fresh independent sample)

- Roots: first 120 valid in `1867000001-1867000300` (static prefixes
  plies cycling `(3,5,7,9,11,13)`; bag>=20, opponent rack>0, >=2
  guard-feasible top-six plays).
- Calibration: 120 fresh static-equity games `1867100001-1867100120`
  (history>=2, bag>=8 states with all four future moves); per-game event
  log-loss delta (candidate four-position average − pooled-rates control)
  with paired bootstrap (20,000 resamples, seed `1867500001`). Y2 MAE
  delta, relative reduction, and transfer F recorded descriptively.
- Selection worlds 12/root `1867200001 + root_index*12 + w`; evaluation
  worlds 16/root `1867300001 + root_index*16 + w` (terminal spread under
  static continuation; realized two-round differential over root round
  plus next own-reply round); native seeds `1867400001 + root_index`.
- Endpoints: event log-loss delta (candidate−pooled control, lower
  better); delta spread candidate−native and candidate−control; delta MP
  candidate−native; realized two-round differential delta
  candidate−control (higher better) mean and lower-quartile delta.
  MEMEs: **+2.0 spread vs native**, **> 0 spread vs control**, **> 0 MP vs
  native**.

### Predeclared Tier 1 decision rule (only reached if Tier 0 passes)

- **Promote to Tier 2** only if ALL hold: log-loss delta mean < 0; delta
  spread vs native mean >= +2.0; delta spread vs control mean > 0; delta
  MP vs native mean > 0; two-round delta mean >= 0 AND lower-quartile
  two-round delta >= 0.
- **Prune (Tier 1 futility/harm stop)** if EITHER: log-loss delta 95% CI
  lower > 0; OR delta spread vs native 95% CI upper < +2.0; OR delta
  spread vs control 95% CI upper < 0; OR delta MP vs native 95% CI upper
  < 0; OR two-round delta mean 95% CI upper < 0.
- Otherwise **inconclusive**: stop the branch without Tier 2 (no strength
  claim either way; a targeted fix would be a new node).

Tier 1 is a selection screen, not a confirmation test: no CI-lower->0
promotion requirement, and no `success`/strength `fail` claim from
Tier 1. Promoted nodes require the separate Tier 2 preregistration/panel.

Seed bands exact-boundary checked before prereg: 0 collisions in the
standalone-seed corpus and 0 ripgrep hits across `docs`, `mitsake`,
`ai-vault-scrabble`, `observability`.

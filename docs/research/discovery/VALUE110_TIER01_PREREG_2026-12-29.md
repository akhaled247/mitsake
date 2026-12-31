# VALUE-110 support-abstention shrinkage: Tier 0/1 screening preregistration (tiered protocol)

**Stage:** TASK.md §2a tiered adaptive protocol. Prior screen
(`VALUE110_ABSTAIN_2026-12-28.md`; rare-regret reduction point PASS 11.19%
but CI crossed zero, transfer F FAIL, spread vs native FAIL) is diagnostic
evidence only. Frozen before Tier 0/1 outcomes on fresh seeds. No Tier 2
panel unless the predeclared promotion rule below fires; no
integration/default change at Tier 0/1.

## Candidate (frozen)

Guard-feasible top-six argmax over 12 common public selection worlds of
the piecewise-shrunk afterstate value `margin + alpha(d) * (Q − margin)`,
where `Q` is the frozen linear ridge on 13 post-reply features, `d` is
the feature-standardized Euclidean distance to the nearest training
state, `alpha(d)` is the frozen calibration piecewise shrinkage (5 bins,
alpha=0 abstention above calibration p95; screen-tool semantics;
terminal worlds settle with actual spread). Weights
`VALUE110_WEIGHTS_2026-12-28.json`, sha256 verified against
`VALUE110_MODEL_FREEZE_2026-12-28.json`. **Frozen control:** constant
global shrinkage matched after selection-world decisions to the
candidate's root-level switch rate vs static-equity top (grid
0.00–1.00 by 0.05, ties closest to frozen alpha0; evaluation outcomes not
consulted for matching). Native comparator: frozen champion depth-1
court.

## Tier 0 — feasibility/activation (fast, non-strength)

On the Tier 1 roots: valid-root yield, selection completion, switch rate
vs native, and selection-phase wall time (selection-worlds pricing loop
only, excluding equity computation, native choice and evaluation; 4 pool
workers). **Pass requires:** 120 valid roots in band; activation 100%;
switch rate >= 1%; mean selection <= 2000 ms/root AND roots with
selection > 4500 ms <= 5%. Tier 0 failure stops as `blocked`. (The prior
screen's 10.41 s/root figure included evaluation; this preregistration
measures the pricing loop only, as in the other Tier 0/1 screens.)

## Tier 1 — bounded screening (fresh independent sample)

- Roots: first 120 valid in `1869000001-1869000300` (static prefixes
  plies cycling `(3,5,7,9,11,13)`; bag>=20, opponent rack>0, >=2
  guard-feasible top-six plays).
- Transfer diagnostic: 80 fresh static games `1869100001-1869100080`
  (frozen candidate/global/unshrunk/legacy MSEs and transfer F recorded
  descriptively).
- Selection worlds 12/root `1869200001 + root_index*12 + w`; evaluation
  worlds 16/root `1869300001 + root_index*16 + w` (all support actions,
  static continuation to terminal; regret = best eval spread mean −
  selected eval spread mean); native seeds `1869400001 + root_index`;
  bootstrap seed `1869500001` (20,000 resamples). Rare decile = roots at
  or above the 90th percentile of root novelty (mean training-neighbor
  distance over simulated post-reply states), training-defined as in the
  prior screen.
- Endpoints: rare-decile regret delta (candidate − matched global, lower
  better); delta spread candidate−native and candidate−matched-global
  (control); delta MP candidate−native; overall regret delta
  candidate−control (lower better) mean and lower-quartile delta.
  MEMEs: **+2.0 spread vs native**, **> 0 spread vs control**, **> 0 MP vs
  native**.

### Predeclared Tier 1 decision rule (only reached if Tier 0 passes)

- **Promote to Tier 2** only if ALL hold: rare-regret delta mean < 0;
  delta spread vs native mean >= +2.0; delta spread vs control mean > 0;
  delta MP vs native mean > 0; overall regret-delta mean <= 0 AND
  lower-quartile overall regret delta <= 0.
- **Prune (Tier 1 futility/harm stop)** if EITHER: rare-regret delta 95%
  CI lower > 0; OR delta spread vs native 95% CI upper < +2.0; OR delta
  spread vs control 95% CI upper < 0; OR delta MP vs native 95% CI upper
  < 0; OR overall regret-delta mean 95% CI lower > 0.
- Otherwise **inconclusive**: stop the branch without Tier 2 (no strength
  claim either way; a targeted fix would be a new node).

Tier 1 is a selection screen, not a confirmation test: no CI-lower->0
promotion requirement, and no `success`/strength `fail` claim from
Tier 1. Promoted nodes require the separate Tier 2 preregistration/panel.

Seed bands exact-boundary checked before prereg: 0 collisions in the
standalone-seed corpus and 0 ripgrep hits across `docs`, `mitsake`,
`ai-vault-scrabble`, `observability`.

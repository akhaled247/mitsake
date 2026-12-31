# RECOVERY-112 joint duplicate clearance: Tier 0/1 screening preregistration (tiered protocol)

**Stage:** TASK.md §2a tiered adaptive protocol. Prior screen
(`RECOVERY112_DUPCLEAR_2026-12-28.md`; transfer F PASS, retained reduction
2.28% FAIL vs 10% gate, spread gates FAIL) is diagnostic evidence only.
Frozen before Tier 0/1 outcomes on fresh seeds. No Tier 2 panel unless
the predeclared promotion rule below fires; no integration/default change
at Tier 0/1.

## Candidate (frozen)

On trigger roots (bag>=20, initial duplicate excess >= 1 excluding S/E/
blank, >=2 guard-feasible top-six plays whose kept duplicate excess
differs; static prefixes plies cycling `(3,5,7,9,11,13)` — the mechanism's
trigger cohort, frozen from the prior screen), guard-feasible argmax of
`static_equity(a) − 3.0 * E[retained_dup_turns(a)]` over 12 common public
selection worlds (static continuation both seats for three own turns;
screen-tool semantics). **Frozen control:** guard-feasible
static-equity top. Static-penalty comparator and native champion depth-1
court also compared.

## Tier 0 — feasibility/activation (fast, non-strength)

On the Tier 1 roots: valid trigger-root yield in the scan band, selection
completion, switch rate vs native, and selection-phase wall time
(retained-duplicate pricing loop only, excluding equity computation,
native choice and evaluation; 4 pool workers). **Pass requires:** 120
valid roots in band; activation 100%; switch rate >= 1%; mean selection
<= 2000 ms/root AND roots with selection > 4500 ms <= 5%. Tier 0 failure
stops as `blocked`. (The prior screen's 4.80 s/root figure included
evaluation; this preregistration measures the pricing loop only, as in
the other Tier 0/1 screens.)

## Tier 1 — bounded screening (fresh independent sample)

- Roots: first 120 valid trigger roots scanning `1870000001-1870003000`
  in seed order (prior yield ≈60 valid per ~500 seeds).
- Transfer diagnostic: 40 fresh static games `1870400001-1870400040`
  (snapshots cap 3/game, duplicate excess >= 1, history>=2, bag>=8;
  mechanistic vs static-penalty retained prediction over 12 worlds/root
  snapshot `1870500001 + (game offset)*36 + ordinal*12 + w`); transfer F
  and MSEs recorded descriptively.
- Selection worlds 12/root `1870100001 + root_index*12 + w`; evaluation
  worlds 16/root `1870200001 + root_index*16 + w` (terminal spread under
  static continuation; retained metrics over root action plus next three
  own turns); native seeds `1870300001 + root_index`; bootstrap seed
  `1870600001` (20,000 resamples). No separate calibration games:
  mechanism endpoints are measured on the policy roots (prior-screen
  construction).
- Endpoints: retained-duplicate-turns delta candidate−control (lower
  better) mean and lower-quartile delta; delta spread candidate−native
  and candidate−control; delta MP candidate−native. MEMEs: **+2.0 spread
  vs native**, **> 0 spread vs control**, **> 0 MP vs native**.

### Predeclared Tier 1 decision rule (only reached if Tier 0 passes)

- **Promote to Tier 2** only if ALL hold: retained-delta mean < 0; delta
  spread vs native mean >= +2.0; delta spread vs control mean > 0; delta
  MP vs native mean > 0; lower-quartile retained delta <= 0.
- **Prune (Tier 1 futility/harm stop)** if EITHER: retained-delta 95% CI
  lower > 0; OR delta spread vs native 95% CI upper < +2.0; OR delta
  spread vs control 95% CI upper < 0; OR delta MP vs native 95% CI upper
  < 0.
- Otherwise **inconclusive**: stop the branch without Tier 2 (no strength
  claim either way; a targeted fix would be a new node).

Tier 1 is a selection screen, not a confirmation test: no CI-lower->0
promotion requirement, and no `success`/strength `fail` claim from
Tier 1. Promoted nodes require the separate Tier 2 preregistration/panel.

Seed bands exact-boundary checked before prereg: 0 collisions in the
standalone-seed corpus and 0 ripgrep hits across `docs`, `mitsake`,
`ai-vault-scrabble`, `observability`.

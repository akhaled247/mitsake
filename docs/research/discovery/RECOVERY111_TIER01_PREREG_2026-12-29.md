# RECOVERY-111 time-to-normal-score pricing: Tier 0/1 screening preregistration (tiered protocol)

**Stage:** TASK.md §2a tiered adaptive protocol. Prior screen
(`RECOVERY111_PRICE_2026-12-28.md`; consecutive-sub20 reduction 5.25% FAIL
vs 10% gate, spread-CI FAIL) is diagnostic evidence only. Frozen before
Tier 0/1 outcomes on fresh seeds. No Tier 2 panel unless the predeclared
promotion rule below fires; no integration/default change at Tier 0/1.

## Candidate (frozen)

On trigger roots (bag>=20, legal maximum <= 20, >=2 guard-feasible
top-six plays; static prefixes plies cycling `(1,3,5)` — the mechanism's
trigger cohort, frozen from the prior screen), guard-feasible argmax of
`static_equity(a) − expected_foregone(a)`, where expected foregone points
are estimated over 12 common public worlds: apply `a`, intervening
max-score replies, follow up to three own turns with static-equity
disposal; stop at first turn with legal maximum >= 25 (censored 4);
accumulate `max(0, 25 − own_actual_score)` on failed turns including
misses (screen-tool semantics). **Frozen control:** guard-feasible
argmax of one-turn `static_equity(a)` (no recovery deduction). Native
comparator: frozen champion depth-1 court.

## Tier 0 — feasibility/activation (fast, non-strength)

On the Tier 1 roots: valid trigger-root yield in the scan band, selection
completion, switch rate vs native, and selection-phase wall time
(recovery-pricing loop only, excluding equity computation, native choice
and evaluation; 4 pool workers). **Pass requires:** 120 valid roots in
band; activation 100%; switch rate >= 1%; mean selection <= 2000 ms/root
AND roots with selection > 4500 ms <= 5%. Tier 0 failure stops as
`blocked`. (The prior screen's reported 5.50 s/root "select" time included
evaluation worlds; this preregistration measures the pricing loop only,
as in the other Tier 0/1 screens.)

## Tier 1 — bounded screening (fresh independent sample)

- Roots: first 120 valid trigger roots scanning
  `1865000001-1865010000` in seed order (chunked parallel scan, screen-tool
  semantics; prior yield ≈60 valid per ~1,260 seeds).
- Selection worlds 12/root `1865100001 + root_index*12 + w`; evaluation
  worlds 16/root `1865200001 + root_index*16 + w` (terminal spread under
  static continuation; low-play follow-up over root action plus next
  three own turns with intervening static replies); native seeds
  `1865300001 + root_index`; bootstrap seed `1865400001` (20,000
  resamples). No separate calibration games: mechanism endpoints are
  measured on the policy roots (prior-screen construction).
- Endpoints: consecutive-sub20 delta candidate−control (initial run of
  actor scores < 20 from the root action; lower better) mean and
  lower-quartile delta; delta spread candidate−native and
  candidate−control; delta MP candidate−native; sub20-count delta
  recorded descriptively. MEMEs: **+2.0 spread vs native**, **> 0 spread
  vs control**, **> 0 MP vs native**.

### Predeclared Tier 1 decision rule (only reached if Tier 0 passes)

- **Promote to Tier 2** only if ALL hold: consecutive-sub20 delta mean
  < 0; delta spread vs native mean >= +2.0; delta spread vs control mean
  > 0; delta MP vs native mean > 0; lower-quartile consecutive delta
  <= 0.
- **Prune (Tier 1 futility/harm stop)** if EITHER: consecutive-delta 95%
  CI lower > 0; OR delta spread vs native 95% CI upper < +2.0; OR delta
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

# VALUE-102 post-reply conversion probability: Tier 0/1 screening preregistration (tiered protocol)

**Stage:** TASK.md §2a tiered adaptive protocol. Prior screen
(`VALUE102_CONVERSION_2026-12-28.md`; Brier calibration PASS, within-root
ranking FAIL) is diagnostic evidence only. Frozen before Tier 0/1 outcomes
on fresh seeds. No Tier 2 panel unless the predeclared promotion rule below
fires; no integration/default change at Tier 0/1.

## Candidate (frozen)

Guard-feasible top-six argmax (score-sacrifice guard reapplied) of mean
`p_win + 0.5 * p_tie` over 12 common coherent public selection worlds after
candidate play, simulated refill, and max-score opponent reply, where
probabilities come from the frozen joint 3-class multinomial-logistic
conversion model on public post-reply states (candidate feature set:
margin+bag plus leave value, max-play score, board tiles, rack composition
and last-move scores; `value102_conversion_weights.json`, sha256 verified
against `VALUE102_MODEL_FREEZE_2026-12-28.json` — candidate and baseline
weight blocks and model-source sha all match). **Frozen control selector:**
the same 12-world procedure with the frozen margin+bag-only baseline
conversion model (the named-signal ablation). Native comparator: frozen
champion depth-1 court.

## Tier 0 — feasibility/activation (fast, non-strength)

On the Tier 1 roots: valid-root yield, selection completion, switch rate
vs native, and selection-phase wall time (selection-values computation
only, excluding native choice and evaluation; 4 pool workers as in the
prior screen). **Pass requires:** 120 valid roots in band; activation
100%; switch rate >= 1%; mean selection <= 2000 ms/root AND roots with
selection > 4500 ms <= 5%. Tier 0 failure stops as `blocked`.

## Tier 1 — bounded screening (fresh independent sample)

- Roots: first 120 valid in `1830000001-1830000300` (static prefixes plies
  cycling `(3,5,7,9,11,13)`; bag>=20, opponent rack>0, frozen top-six
  equity support all plays).
- Calibration: 120 fresh static-equity games `1830100001-1830100120`;
  every start-of-turn post-reply state (history>=2, bag>=8, both actor
  perspectives) labelled by final public outcome; per-game 3-class Brier
  delta (candidate − margin+bag baseline, equal game weighting) with
  paired bootstrap (20,000 resamples, seed `1830500001`); pooled Brier
  and relative reduction also recorded.
- Selection worlds 12/root `1830200001 + root_index*12 + w`; evaluation
  worlds 16/root `1830300001 + root_index*16 + w` (all support actions,
  static continuation to terminal); native seeds `1830400001 +
  root_index`.
- Endpoints: Brier delta (candidate−baseline, lower better); delta spread
  candidate−native and candidate−baseline(control); delta MP
  candidate−native; top-choice regret delta candidate−baseline (lower
  better; best supported action mean MP minus selected action mean MP)
  mean and lower-quartile delta. MEMEs: **+2.0 spread vs native**,
  **> 0 spread vs baseline control**, **> 0 MP vs native**.

### Predeclared Tier 1 decision rule (only reached if Tier 0 passes)

- **Promote to Tier 2** only if ALL hold: Brier delta mean < 0; delta
  spread vs native mean >= +2.0; delta spread vs baseline mean > 0; delta
  MP vs native mean > 0; regret-delta mean <= 0 AND lower-quartile regret
  delta <= 0.
- **Prune (Tier 1 futility/harm stop)** if EITHER: Brier delta 95% CI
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

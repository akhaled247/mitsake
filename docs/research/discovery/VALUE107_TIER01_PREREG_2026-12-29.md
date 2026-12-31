# VALUE-107 agreeing-teacher distillation: Tier 0/1 screening preregistration (tiered protocol)

**Stage:** TASK.md §2a tiered adaptive protocol. Prior screen
(`VALUE107_DISTILL_2026-12-28.md`; coverage PASS, pair-accuracy gain
+0.46pp FAIL vs 5pp gate, transfer F PASS) is diagnostic evidence only.
Frozen before Tier 0/1 outcomes on fresh seeds. No Tier 2 panel unless
the predeclared promotion rule below fires; no integration/default
change at Tier 0/1.

## Candidate (frozen)

Pairwise ridge ranker (alpha=10, no intercept) trained **only on agreeing
teacher pairs** (shallow static teacher and reply-aware teacher rank an
action pair in the same strict direction over 8 common public worlds),
scoring actions by `w · [equity/50, score/50, leave_value/20,
placements/7, hooks/20]` (screen-tool semantics). Policy selector:
guard-feasible top-six argmax of the candidate ranker score (deterministic
action features; no selection worlds). **Frozen control selector:** same
argmax with the indiscriminate-imitation ranker trained on all strict
training pairs labelled by average teacher score. Native comparator:
frozen champion depth-1 court. Rankers are fit within this run on the
calibration train split only (first 60 of 120 calibration roots) and
frozen before policy-root evaluation — the prior screen trained within
its run likewise (no frozen weights file exists).

## Tier 0 — feasibility/activation (fast, non-strength)

On the Tier 1 policy roots: valid-root yield, selection completion,
switch rate vs native, and selection-phase wall time (action-feature +
argmax computation only, excluding native choice and evaluation).
**Pass requires:** 120 valid roots in band; activation 100%; switch rate
>= 1%; mean selection <= 2000 ms/root AND roots with selection > 4500 ms
<= 5%. Tier 0 failure stops as `blocked`.

## Tier 1 — bounded screening (fresh independent sample)

- Policy roots: first 120 valid in `1855000001-1855000300` (static
  prefixes plies cycling `(3,5,7,9,11,13)`; bag>=20, opponent rack>0,
  >=2 guard-feasible top-six plays).
- Calibration: 120 fresh roots `1855100001-1855100300` (first 120 valid,
  same prefix/filter discipline); teacher worlds 8/root
  `1855200001 + root_index*8 + w` (static terminal teacher and
  reply+static terminal teacher). Rankers fit on the first 60 roots;
  held-out pair accuracy on the last 60 roots' agreeing pairs; per-root
  accuracy delta (candidate − indiscriminate control) paired bootstrap
  (20,000 resamples, seed `1855500001`). Coverage, pooled gain, and
  transfer F (accuracy odds ratio) recorded descriptively.
- Evaluation worlds 16/root `1855300001 + root_index*16 + w` (all support
  actions, static continuation to terminal); native seeds `1855400001 +
  root_index`.
- Endpoints: pair-accuracy delta (candidate−control, higher better);
  delta spread candidate−native and candidate−control; delta MP
  candidate−native; top-choice regret delta candidate−control (lower
  better) mean and lower-quartile delta. MEMEs: **+2.0 spread vs native**,
  **> 0 spread vs control**, **> 0 MP vs native**.

### Predeclared Tier 1 decision rule (only reached if Tier 0 passes)

- **Promote to Tier 2** only if ALL hold: pair-accuracy delta mean > 0;
  delta spread vs native mean >= +2.0; delta spread vs control mean > 0;
  delta MP vs native mean > 0; regret-delta mean <= 0 AND lower-quartile
  regret delta <= 0.
- **Prune (Tier 1 futility/harm stop)** if EITHER: pair-accuracy delta
  95% CI upper < 0; OR delta spread vs native 95% CI upper < +2.0; OR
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

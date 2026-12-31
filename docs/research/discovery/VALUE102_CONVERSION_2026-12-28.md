# VALUE-102 post-reply conversion probability: local development screen (gate failed, closed)

**Tree node:** VALUE-102 (parent A102).
**Status:** local development screen only; default-off experiment code only; no
external panel, official seeds, promotion, or strength claim. **Gate failed on
within-root policy ranking; route closed without retuning.**

## Preregistered mechanism and freeze

Opt-in `value_conversion_probability` design (not integrated into the agent
because the screening gate failed before panel): frozen top-six `equity`
support, original score-sacrifice guard, 12 common coherent public selection
worlds per root, unknown refill drawn inside each public world, max-score
opponent reply from the world's simulated opponent rack, and a joint 3-class
(`loss`, `tie`, `win`) multinomial-logistic conversion model on public
post-reply states. Named candidate signals beyond margin+bag are actor-rack
leave (KLV), actor max-play score on the public board, board tiles, rack
composition, and public last-move scores. Model frozen before holdout:
`VALUE102_MODEL_FREEZE_2026-12-28.json`; runtime weights
`mitsake/scrabble_engine/value102_conversion_weights.json`.

Fresh seed bands were exact-boundary collision-scanned across `docs`,
`mitsake`, `ai-vault-scrabble`, `observability`: **0 hits** (excluding the new
VALUE-102 prereg/script themselves). All bands and methodology are in
`VALUE102_CONVERSION_PREREG_2026-12-28.md`.

## Training development data (randomized guarded alternatives)

320 fresh games (`9110000001-9110000320`) under randomized legal guarded
alternatives at bag>=20 with logged propensities:
- 5,291 public post-reply state rows (labels: 2,626 loss / 14 tie / 2,651 win),
  4,975 decisions logged; 2,678 randomized decisions with propensities
  `{1/6, 1/5, 1/4, 1/3, 1/2}`.
- Joint 3-class candidate Brier 0.33053 vs margin+bag alone 0.34971
  (train accuracy 0.7443 vs 0.7267).
- Evidence: `VALUE102_TRAINING_EVIDENCE_2026-12-28.json`,
  `VALUE102_TRAINING_ROWS_2026-12-28.jsonl.gz`,
  `VALUE102_TRAINING_DECISIONS_2026-12-28.jsonl.gz`.

## Holdout results (fresh disjoint seeds)

### Held-out Brier calibration — PASS

120 fresh static-equity games (`9110100001-9110100120`), 1,989 held-out
post-reply states, equal-game cluster bootstrap (20,000 resamples, seed
`9110600001`):

| Metric | Margin+bag baseline | Candidate conversion | Result |
|---|---:|---:|---:|
| 3-class Brier | 0.340972 | 0.323121 | **5.235% relative reduction** (95% CI **3.133% to 7.674%**) |
| Log loss | 0.517926 | 0.495300 | 4.369% relative reduction |
| Brier `|margin| <= 50` | 0.418659 | 0.398686 | +4.771% |
| Brier `50 < |margin| <= 100` | 0.271752 | 0.248005 | +8.738% |
| Brier `|margin| > 100` | 0.140974 | 0.139351 | +1.151% |

Gate `>=2%` relative Brier reduction with paired CI lower >0: **PASS**.

### Held-out within-root ranking — FAIL

80 fresh roots (`9110200001-9110200080` used), 12 disjoint selection worlds
per root (`9110300001-9110300960`), 16 disjoint evaluation worlds per root
(`9110400001-9110401280`), all six frozen supported actions evaluated per
root; native champion seeds `9110500001-9110500080`.

| Policy | Mean eval MP | Mean top-choice regret |
|---|---:|---:|
| Candidate conversion | **0.461719** | **0.118359** |
| Margin+bag baseline | 0.473047 | 0.107031 |
| Mean post-reply margin ablation | 0.473047 | 0.107031 |
| Native champion control | 0.469922 | 0.110156 |

- Candidate minus margin+bag baseline: **-0.011328 MP**, root-cluster 95% CI
  **[-0.033984, +0.009766]**.
- Candidate minus native champion: **-0.008203 MP**, 95% CI
  **[-0.030469, +0.011719]**.
- Baseline minus native: +0.003125 MP (95% CI [-0.017969, +0.023438]).
- Pairwise ranking accuracy: candidate 0.5413, baseline 0.5293, margin
  ablation 0.5325; candidate switched vs native on 24/80 roots, guard
  overrides 22 vs baseline 13.
- Selection decision mean/max 954 ms / 2,100 ms on 4 workers (within budget,
  but ranking gate failed regardless).
- All 80 roots completed; 1,989 Brier rows completed.

**Gate failed:** candidate evaluation MP below both baseline and native; paired
candidate-minus-baseline CI lower was not >0; candidate regret was worse than
baseline. Route closed without retuning, panel, official blocks, promotion, or
default change.

Raw evidence: `VALUE102_HOLDOUT_RESULTS_2026-12-28.json`;
model/tool: `mitsake/scrabble_engine/value_conversion_model.py`,
`docs/research/discovery/tools/value102_conversion.py`.

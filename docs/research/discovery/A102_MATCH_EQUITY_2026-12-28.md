# A102 direct match-equity local development screen (gate failed, closed)

**Tree node:** A102 (parent ROOT).
**Status:** ROOT H local development only; default-off; no official seeds,
promotion, defaults, engine change, or strength claim. **Gate failed on paired
MP CI lower >0 and candidate-vs-native MP; route closed without retuning.**

## Design executed (frozen preregistration)

- 400 fresh randomized guarded-policy games (`9170000001-9170000400`; 6,595
  public post-reply state rows, 6,201 logged decisions, 3,335 randomized
  guarded choices with propensities) fitted joint 3-class
  (`loss/tie/win`) multinomial-logistic direct match-equity models: candidate
  13 public-state features vs frozen margin+bag subset control. Weights
  frozen in `a102_match_equity_weights.json`, hash recorded in
  `A102_MODEL_FREEZE_2026-12-28.json`.
- Holdout Brier on 120 fresh static-equity games (`9170100001-9170100120`;
  1,950 states, game-cluster bootstrap seed `9170600001`): baseline 0.32403,
  candidate 0.30582, **relative reduction 5.619%** (95% CI 3.164%–8.241%),
  Brier delta -0.01821 CI [-0.02523,-0.01099]; log loss 0.64702→0.62281.
  Margin strata: |margin|<=50 +5.85%, 50<|margin|<=100 +6.57%, >100
  -11.65% (small high-margin tail). **Brier gates PASS.**
- Holdout policy: 80 fresh roots (`9170200001-9170200080`), 12 selection
  worlds / 16 disjoint evaluation worlds per root, all six support actions
  evaluated under static continuation. Candidate and baseline selected only
  among guard-feasible actions (`score >= floor`), so zero guard overrides.
  - Mean eval MP: candidate **0.44414**, margin+bag baseline **0.43242**,
    mean-reply-margin ablation **0.43086**, native champion **0.44453**.
  - Candidate − baseline **+0.01172 MP**, root bootstrap 95% CI
    **[-0.01055, +0.03477]** → **FAIL lower bound >0**.
  - Candidate − native **-0.00039 MP**, CI [-0.0250,+0.02384] → **FAIL
    candidate > native**.
  - Candidate − margin ablation +0.01328 CI [-0.00938,+0.03672].
  - Top-choice regret candidate 0.11406 vs baseline 0.12578 vs native 0.11367;
    pairwise ranking accuracy 0.5686 vs 0.5191. Switches vs native 42/80, vs
    baseline 46/80. Selection timing mean/max 503 ms / 1,183 ms (under 5 s
    cap, but policy gate failed).
- No SearchAgent option integration or panel was performed because policy gate
  failed; no score-floor breach, no hidden inputs, all roots completed.

## Decision

**FAIL / CLOSED.** Direct match-equity calibration improved Brier, but
held-out paired MP CI lower was not >0 and candidate did not exceed native
champion. No retuning, extra roots, integration, external panel, official
seeds, default change, or strength inference.

Evidence: `A102_MATCH_EQUITY_PREREG_2026-12-28.md`,
`A102_MODEL_FREEZE_2026-12-28.json`,
`A102_TRAINING_EVIDENCE_2026-12-28.json`,
`A102_HOLDOUT_RESULTS_2026-12-28.json`,
`docs/research/discovery/tools/a102_match_equity.py`.

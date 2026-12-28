# RENEW-TURN finite-pool draw-slot surplus: local screen (gate failed, closed)

**Tree node:** RENEW-TURN (parent RENEW).
**Status:** ROOT H planning/diagnostic only; default-off; no official seeds,
promotion, defaults, engine change, or strength claim. **Gate failed on held-out
supply interaction and policy net lower bounds; route closed without retuning.**

## Fixture and frozen models

- Fresh static-equity self-play prefixes: 4096 train games
  (`9160000001-9160004096`) and 4096 holdout games
  (`9161000001-9161004096`), preselected actor seat/own turn `{4..10}`.
  In-range `bag 20-50` roots with a guard-feasible pair differing by >=2
  placements, static equity gap <=3.0, frozen first-turn `p_one` gap <=0.10
  (RENEW one-step predictor reused frozen): **244/4096 training pairs
  (5.96%)** and **242/4096 holdout pairs (5.91%)**.
- Public pair features: `d_extra`, `d_klv`, `d_equity`, `supply_quality`
  (public unseen `TILE_LEAVE` mean), `finite_pool_marginal = d_extra *
  supply_quality * (1 - d_extra/(total_unseen+1))`. Training target: paired
  long-minus-short terminal spread on 8 fresh common worlds under static
  continuation. OLS models frozen; train finite-pool coefficient **+3.083**
  (`d_extra` coefficient -5.873, other covariates d_klv/d_equity); shuffled
  placebo fit on permuted feature.
- Holdout: 16 fresh common worlds per pair root, evaluated under C1
  static-equity and C2 reply-aware guarded depth-1; frozen train supply median
  0.8328 split 120 favorable / 122 poor roots.

## Results

### Primary C1 static-equity continuation

| Metric | Mean | 95% cluster bootstrap CI |
|---|---:|---:|
| Candidate policy − constant turnover baseline | +0.3440 | **[-0.7283, +1.4463]** |
| Candidate policy − shuffled feature placebo | +0.1885 | **[-1.4003, +1.8120]** |
| Shuffled placebo − constant baseline | +0.1555 | [-1.2120, +1.5320] |
| Observational long − short spread | +2.8561 | [+0.0318, +5.6592] |
| Supply interaction: favorable − poor | **+2.9539** | **[-2.6816, +8.6438]** |
| All-natural-game weighted candidate net vs constant | +0.0203 | [-0.0428, +0.0854] |

Own/opponent components of observational long-short by stratum:
favorable own -4.524, poor -5.082; favorable opp -8.870, poor -6.473
(differences share opposing signs, net interaction CI crosses zero).

### C2 reply-aware guarded continuation (sensitivity)

Candidate − constant **-0.4780** CI [-1.6165,+0.6434]; candidate − shuffled
**-1.1583** CI [-2.6891,+0.3004]; supply interaction **+0.0661** CI
[-5.4446,+5.5138]; observational long-short +0.4052 CI [-2.3223,+3.1361].

## Gates

- Training finite-pool coefficient positive: PASS (+3.083).
- Holdout supply interaction >=+1 point with CI lower >0: **FAIL**
  (interaction +2.954 but CI lower -2.682).
- C1 candidate net vs constant turnover CI lower >0: **FAIL**.
- C1 candidate net vs shuffled placebo CI lower >0: **FAIL**.
- Pair coverage and all roots complete: PASS; no hidden draw features, no
  realized-draw inputs; own/opponent decomposition reported.

## Decision

**FAIL / CLOSED.** No retuning, expansion, online enumeration, default change,
or external panel.

Evidence: `RENEW_TURN_SUPPLY_PREREG_2026-12-28.md`,
`RENEW_TURN_TRAIN_2026-12-28.json`,
`RENEW_TURN_RESULTS_2026-12-28.json`,
`docs/research/discovery/tools/renew_turn.py`.

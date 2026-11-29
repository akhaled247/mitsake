# M828 preregistration: real-position cross-fitted rack controls

**Date:** 2026-11-22. **Tier:** mechanism isolation on fresh, legal local positions. **Status:** preregistered; no positions or outcomes collected at registration. **No Macondo, official seeds, or competitive strength claim.**

## Question and hypothesis

M827 found that action-specific regression controls can improve fixed-budget move ranking in a synthetic aligned response family, while producing only a small within-gate regret penalty in the null family. M828 asks whether the same frozen mechanism has useful covariance on actual NWL23 legal-state depth-two values. Hypothesis: rack face points, vowel count, blank count, and high-value consonant count explain enough action-specific value variation that cross-fitting improves common-world action-contrast estimates on held-out reachable roots.

Falsifier: aggregate contrast error does not improve by 10%, fewer than four of six roots improve, or the treatment increases held-out-reference regret on more than two roots. A failed result closes this feature set and estimator for this value kernel; it does not falsify control variates generally.

## Frozen cohort, kernel, and compute

- Generate local games using NWL23 and `RandomAgent(mode="plays")`, seeds 8280101 through 8280200 in order. Capture the first public decision per game meeting rack size 7, bag count 1-20, a positive opponent rack, and legal-play band 12-99, 100-299, or >=300. Retain two roots per band, one per game. If all six are not captured by seed 8280200, stop as capture-feasibility shortfall and do not evaluate partial strata.
- At each root use the current Rust/Python parity-checked `equity_score_union` top-12 legal action support and `native_diagnostic_depth2_trial_values(..., transition="legal_state")`. Freeze 320 independently sampled public-unseen opponent racks and evaluator seeds per root before computing values. Worlds 0-63 are the estimator sample; 64-319 are an independent reference sample. All 12 actions share each world. Each world is a uniform without-replacement rack draw from the public unseen multiset.
- Control features are sums over the sampled opponent rack: face points, vowels (A/E/I/O/U), blanks, and consonants worth >=4. Standardize with exact finite-population means and variances for the known public unseen multiset and opponent rack size. Apply M827's unchanged two-fold (32/32) centered ridge fit, penalty 1.0, action by action; each fitted coefficient is applied only to the opposite fold and the two estimates are averaged. Raw control is the 64-world common-rack mean. No feature selection, coefficient tuning, or treatment-driven candidate changes.
- Evaluate estimators against the independent 256-world reference. Primary metric: mean squared error of per-action values centered by their 12-action mean, summed equally across roots. Secondary metrics: count of roots with lower centered contrast MSE; reference regret of each estimator-selected action; and per-root control-response variance / fitted coefficient diagnostics. The reference is itself Monte Carlo and must be labeled as noisy, not exact.
- Gate: at least 10% lower aggregate centered contrast MSE, improvement on at least 4/6 roots, and no more than two roots with worse reference regret. These are exploratory mechanism gates on six roots, not inferential strength criteria. Report every root and do not replace the cohort or retune after observing outcomes.

## Integrity, limits, and stop rules

Before values, check source/runtime hashes, local NWL23 attribution, all six cohort quotas, public unseen count and rack-size accounting, legal top-12 support parity, unique candidate identities, 320 unique world keys per root, exact feature moments by enumeration on a tiny finite multiset, finite values, and public-view immutability. Stop before outcome analysis on any failure. Hard cap: 300 seconds aggregate evaluation and 75 seconds per root; preserve progress and classify a cap as a resource shortfall, not evidence against the estimator. Refuse overwrites. No production integration, default change, seed/promotion decision, or strength claim follows from any M828 result.

## Reproduction

From the repository root run `mitsake/.venv/Scripts/python.exe ai-vault-scrabble/AI_Vault/experiments/m828_real_position_crossfit.py`. Inputs, frozen cohort, one-shot per-root progress, final JSON, and checksum manifest are stored beside this registration. M827's synthetic seed 82701 is not reused as real outcome data.

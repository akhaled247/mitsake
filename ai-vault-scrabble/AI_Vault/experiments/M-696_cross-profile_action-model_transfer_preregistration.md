# M696 preregistration: cross-profile transfer of the M632 action model

**Status:** preregistered 2026-11-17 before M696 seeds, collection, or analysis. **Primary family:** Data, opponent characterization, or empirical behavioral models (selected by the M695 three-family slate). **Secondary:** Belief-state modeling.

## Question and hypothesis

M632 independently confirmed that a frozen static-equity softmax model with temperature T=6 at public bag counts >=10 and T=4 below 10 predicts Macondo v0.13.9 SIMMING_BOT action choices better than fixed T=4 (+0.1895 nats/play; game-cluster 95% CI [+0.0811,+0.3080]) on its registered cohort. M696 tests whether that same frozen policy transfers to fresh `HASTY_BOT` action traces while independently replicating its SIMMING_BOT predictive gain.

Hypothesis: T6/T4 has higher mean legal-action log likelihood than fixed T4 on the equal-weighted two-profile panel, and neither profile has a negative point estimate. This is action-prediction evidence only. No temperature fitting, model update, search integration, or competitive-strength claim is authorized by this preregistration.

## Baseline and treatment

- Baseline: static-equity softmax with fixed T=4 at every public bag count.
- Treatment: frozen M632 phase map, T=6 when `bag_count_before >= 10`, T=4 otherwise.
- Candidate action support: the complete set of legal plays generated from the frozen public board and true acting rack, replay-verified against NWL23. Exchanges and non-play turns are excluded by the M632 frozen scoring rule; report exclusions by profile and phase.
- No fitting or selection on M696 data. The treatment parameters, phase boundary, log-likelihood formula, support, bootstrap, and thresholds are fixed before collection.

## Opponents and fresh seed map

- Pin Macondo v0.13.9, NWL23, the local `macondo-cgp-bot` v0.13.9 helper, CGP/rules settings, helper timeouts, one bot thread, executable hashes, and the M632 baseline Mitsake configuration before running.
- Collect 20 complete games each against `macondo-hasty` and `macondo-simming`. The two configured profiles are distinct; the HASTY/SIMMING contrast is the transfer question. Do not describe `macondo-elite` as independent because its current local bridge is SIMMING_BOT-backed.
- Once collector/runtime freezes pass, reserve HASTY seeds **20296418-20296437** and SIMMING seeds **20296438-20296457**. Use each seed once and capture both starting seats in a balanced alternating schedule. No seed overlap with M632, M680, or M695. No replacement games.
- A single collection attempt has a 3,600-second wall cap. Any incomplete game, helper panic/timeout, seed/profile mismatch, or integrity failure retires the entire panel; do not inspect partial rack labels or replace seeds.

## Primary metric, uncertainty, and decision criteria

For each eligible Macondo play, compute `log P(action | board, rack, bag phase)` using the complete legal NWL23 play set and frozen softmax temperatures. For each game, average treatment-minus-baseline log likelihood over eligible plays. The primary estimate is the equal-weight mean of the HASTY and SIMMING profile means. Compute a two-sided 95% percentile bootstrap interval with 20,000 replicates, resampling whole games within profile and averaging profile means equally. Freeze and hash the scorer before collection.

- Predictive-transfer pass: equal-profile mean >= +0.02 nats/eligible play, bootstrap 95% lower endpoint > 0, and both profile-specific point estimates > 0.
- Evidence against the overall model: 95% upper endpoint < 0 with all integrity and minimum-coverage gates passed.
- Otherwise: inconclusive. A SIMMING gain with a HASTY loss is profile-specific evidence and does not count as general transfer.
- Minimum coverage: >=15 complete games/profile, >=200 eligible plays/profile, and >=50 eligible plays in each public bag phase/profile. A coverage miss is infeasible/inconclusive, never evidence about the model.

Report per-profile and per-phase play counts, game means, intervals, move-support coverage, exclusion reasons, seat balance, helper/search timing, complete game counts, and all hashes. No across-play IID intervals. No secondary metric may replace the primary estimate.

## Integrity and reproducibility gates

1. Before seeds: verify executable/helper/lexicon/version hashes; native extension exports; T4/T6 routing from public `bag_count_before`; complete legal-play scoring; exact selected-action probability normalization; and the expected CLI vectors for both profiles.
2. Freeze collector, panel command, runtime environment, scorer, bootstrap code/seed, and input manifest before reservation. Use the repository `.venv` interpreter explicitly and a parent-enforced 3,600-second process-tree timeout.
3. After collection and before rack-label scoring, verify all 40 games are terminal, every seed/profile/seat matches the map, every Macondo play replays uniquely from its acting rack, tile conservation holds, and no Mitsake acting rack is present in the scoring stream. Hash all artifacts before opening action labels.
4. Score once. Do not tune temperatures, refit, change support/thresholds, or rerun on these games.

## Falsification and limits

If both profile point estimates fail the positive direction and the overall CI upper endpoint is below zero, reject transfer of this fixed phase model to this two-profile distribution. If HASTY is negative but SIMMING remains positive, conclude style-specific prediction rather than a general model failure. Low coverage, integrity failure, or a timeout makes the study infeasible. None of these results establishes that sampling from the model improves game strength.

## External research and provenance

Richards and Amir's IJCAI-07 Scrabble study infers hidden rack tiles from prior plays with a Bayesian model and biases multi-ply simulations; its historical evaluation reports competitive gains, but it does not test M632's public bag-phase temperature map or current Macondo profiles. M696 transfers only the principle that observed action choices contain opponent information and evaluates predictive generalization directly. Source: https://ijcai.org/proceedings/2007/239 (Richards & Amir, *Opponent Modeling in Scrabble*, 2007). The official Macondo upstream repository is https://github.com/domino14/macondo and identifies GPL-3.0; M696 invokes pinned local executables only and copies no upstream source.

M632 artifacts used solely to define the already-frozen model and scoring method: `M-632_confirmation_results.md`, `M-632_phase_conditioned_choice_preregistration.md`, and `M-632_confirmation_analysis.json`. Do not reopen those outcomes for fitting. M695 local roots and all retired M695 seed frames are excluded.

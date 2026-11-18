# M705 preregistration: profile-conditioned rack posterior

**Date:** 2026-11-17. **Primary family:** Belief state, rack inference, and hidden-information modeling (family change after M704 Data streak 1). **Secondary family:** Data/opponent characterization. **Class:** fresh rack-prediction diagnostic; no decision-value or strength claim.

## Hypothesis and mechanism

When a public opponent play is observed, the posterior probability of each possible opponent rack should be proportional to its unseen-tile prior multiplied by the likelihood of that play under the opponent's policy. M704 found distinct, independently confirmed phase maps for pinned Macondo profiles. Applying those frozen profile maps inside the rack posterior may improve held-out estimates of the post-play opponent rack's 27-type tile composition compared with (a) one shared M704 T4/T4 map and (b) Mitsake's exact existing `phase_conditioned_action_temperature` schedule: T6 only when both bag-before-action and current bag are >=10, otherwise T3.

This is a test of profile-conditioned likelihoods inside hidden-rack inference. It is not another action-prediction fit: M705 uses no M704 action labels to score its own models, and does not refit temperatures. It is not a strength test. The proposed probability mechanism is `P(rack | observed play, public history, profile) ∝ P(rack | unseen counts, public history) * P(observed play | rack, public board, frozen profile/phase policy)`; then account for the opponent's refill draw using the existing posterior updater.

Treatment maps are frozen from M704 development: HASTY T2/T2 and SIMMING T6/T6 for bag-before-action phases >=10 / <10. The shared-map comparator is T4/T4. The deployed phase-schedule comparator calls the existing `phase_conditioned_action_temperature(previous_view, previous_move, current_view)` unchanged. All arms use identical posterior implementation, public transitions, proposal seeds, 64 particles, normalized batch softmax, batch size 64, and 500 ms inference cap. Use `leave_coefficient=1.0` for all arms to isolate the exact M704 choice model; no M640 leave-value adjustment is introduced.

## Data and selectors

- Collect 40 fresh complete NWL23 Macondo v0.13.9 games/profile: HASTY seeds **20296538-20296577**, SIMMING **20296578-20296617**. Alternate Mitsake's seat by game index within each profile. Seeds are one-shot; no replacements or pooling with M638/M640/M704.
- Play each game to legitimate terminal settlement; do not cap at 16 plies, because the low-bag phase must be observed. Preserve the pinned Macondo helper, lexicon, CGP bot, ONNX runtime and Mitsake runtime. One collection attempt, 7,200-second total wall cap. Any helper error, timeout, truncated nonterminal output, seed/source mismatch or replay failure retires the complete block.
- Freeze collection outputs and source/runtime hashes before selecting states. Select at most the first eligible public state per game **per phase** using the M638 selector: at least five earlier search-seat plays; the current search-seat decision follows a Macondo play; the immediately preceding search action was a play using 1-6 tiles; and bag nonempty. Classify high phase if public bag-before-action >=10 and low phase if 1-9. M705 requires >=30 eligible distinct games/profile overall and >=8 distinct games contributing a state in each phase/profile; otherwise dispose as infeasible before rack labels are opened.
- Capture Macondo's acting rack only in the sealed telemetry used for post-prediction scoring. Selector, posterior calls, state filtering, seeds and arm outputs must not read this rack. Freeze selected states and all paired prediction vectors before opening labels.

## Prediction and scoring

At each selected state, make three paired posterior calls from the identical public transition and proposal seed: profile map (treatment), shared T4/T4, and existing phase schedule. Each posterior returns weighted rack particles. Predict the post-action rack's 27 tile-type probabilities as the weighted mean composition, with each rack's count divided by the public opponent rack size. Score against the sealed actual Macondo rack using the existing M638 normalized 27-type composition Brier (sum of squared per-type frequency errors divided by 27). If an arm falls back or has no valid posterior, use the public unseen-tile uniform composition for that arm; retain and score the fallback rather than dropping the state.

Primary endpoint: treatment-minus-shared-map per-game Brier, first average eligible states within game and then games equally within profile and profiles equally. Secondary descriptive endpoint: treatment-minus-existing-phase-schedule Brier. Report both profiles and high/low phases. Use paired game-cluster bootstrap with 20,000 replicates and PCG64 seed **70520261117**. No repeated looks or threshold changes.

Advancement of this prediction mechanism requires all of:

1. At least 30 eligible distinct games/profile and 8 states in each phase/profile, with frozen label-blind selection and complete public replay.
2. Primary equal-profile treatment-minus-shared Brier 95% bootstrap upper endpoint below **-0.00001**.
3. Each profile-specific point estimate no worse than **+0.00010** Brier (harm guard).
4. Treatment mean Brier no worse than the public unseen-tile uniform-composition baseline by more than **+0.00010**.
5. At least 75% of calls/profile complete within 500 ms; all arm fallbacks remain in operational score. Report inference wall time, fallback rate and effective sample size.

An upper endpoint <=0 with support/integrity passing is evidence against this profile-conditioned posterior mechanism; other gate misses are inconclusive or infeasible. Passing supports rack prediction only. A fresh preregistration on decision regret or competitive match strength is mandatory before using this in a playing-strength claim or production setting.

## Source/runtime and reproducibility

Use the existing M638 replay, selection, posterior and scoring contracts as the starting point; audit current `update_rack_posterior`, the live 64-particle/500ms phase-budgeted path, and EX043's 16-ply collection behavior before implementation. Freeze the M704 selected maps and source hashes as fixed inputs, but do not read M704 confirmation labels or deltas during M705 scoring. Pin Macondo v0.13.9+NWL23.kwg+cgp-bot, ONNX, helper master seed/thread/timeout, local native extension, Python environment and NWL23 hashes. Verify profile identity and alternating seats. Preserve all failed attempts and artifacts. No production/default/champion/EX-182 changes.

# M635 preregistration: fresh phase-likelihood rack posterior cohort

**Date:** 2026-11-14. **Primary family:** Belief state, rack inference, hidden-information modeling (substantive streak 2). **Class:** fresh held-out rack-prediction diagnostic. No playing-strength or production claim.

## Motivation and hypothesis

M632 independently confirmed the public-bag-conditioned full-support action model T6 for bag>=10 and T4 below 10 as a predictor of Macondo action choices. M634 attempted to test whether that likelihood improves latent-rack inference, but its 20-game label-blind cohort had only 14 low-phase eligible game groups versus the preregistered 15 minimum. It stopped before posterior computation and before reading any rack label. M634's seeds are spent and retired; no data, state, label, or outcome from that cohort may be included in M635.

M635 repeats the unchanged latent-rack hypothesis on a fresh, fixed 40-game cohort. For each hypothetical pre-play rack, weight the tile-count prior by the probability of the observed Macondo play under M632's frozen phase temperature. Predict lower post-move hidden-rack composition Brier than the current T3 posterior. Uniform unseen-tile composition remains a calibration guardrail. The larger cohort directly addresses M634's observed 70% low-phase state availability; it does not change the model or result threshold.

## External mechanism and limits

Richards and Amir's IJCAI-2007 Scrabble method factors the posterior into a hypergeometric prior over opponent leaves and a likelihood for the observed play. Their implementation uses a deterministic 0/1 likelihood based on whether that play is the static top move, assumes the computer opponent uses the same evaluator, and studies Quackle 0.91. M635 substitutes the independently confirmed current-Macondo softmax action likelihood, not the paper's historical strength claim. See `M-634_research_diversity_slate.md` for source-level transfer notes and other candidates.

## Frozen collection and state selection

- Collect exactly 40 complete NWL23 games, seeds **20270883-20270922**, against pinned Macondo v0.13.9 `SIMMING_BOT`, 12-second context, one helper thread, EX-182 Mitsake control, and the repository venv. Freeze all source, environment, helper, binary, data, and scorer hashes before collection. Hard cap 7,200 seconds; stop and retire the complete block at the first helper failure/panic or cap. No replacements, retries, conditional block, or pooling.
- Capture public turn transitions and Macondo's acting rack only as an offline scoring label. Label-blind replay validates public board, score, bag, rack-size, seed, and terminal transitions. The predictor removes `acting_rack_before` before processing rows; a separate scorer can open labels only after prediction vectors and selected states are hash-frozen.
- Select the first eligible search-seat decision per game in each phase, at most two states per game. Preserve M634's exact selector: at least five earlier search-seat plays; current search-seat decision follows a Macondo play; immediately preceding search action was a play using 1-6 tiles; current public bag is nonempty. Phase is the public bag immediately before the observed Macondo action, high `>=10`, low `1-9`.
- Require at least **20 distinct game groups and 20 states in each phase** before generating posterior predictions or opening rack labels. If either phase is below 20, stop as cohort infeasible; no outcome metrics, replacements, or selector edits.

## Frozen posterior calls

At each selected state, call the existing normalized, batch-softmax `update_rack_posterior` twice with identical public transitions, per-state proposal seed, 64-particle budget, 64-rack batch, and 500ms inference cap:

1. Control: fixed T3, the current posterior setting.
2. Treatment: M632 phase map, T6 for high bag and T4 for low bag.

Fallback behavior remains operationally uniform and is scored as such. No fitting, temperature search, particle-budget tuning, support truncation, or changes based on collected labels. The actual opponent rack after the observed action is the target. Brier is the mean squared error across 27 tile types after normalizing tile counts by rack size.

## Outcomes and advancement gates

- Primary: equal-weight mean of the high-phase and low-phase per-game mean `Brier(T6/T4 phase) - Brier(T3)`. Resample whole game clusters in 20,000 bootstrap replicates with fixed analysis seed 635.
- Prediction support passes only if the upper two-sided 95% game-cluster bootstrap endpoint is below **-0.00001**.
- At least 75% of control and treatment calls must complete in each phase; fallbacks remain in the operational primary score.
- Phase guardrail: each phase point estimate must be <= **+0.00010** Brier versus T3.
- Uniform calibration guardrail: equal-phase-weighted treatment mean Brier must be no more than **+0.00010** above uniform.
- Integrity: all 40 games complete; exact public transition replay; >=20 game groups per phase; actual-rack labels withheld until prediction freeze; same proposal seeds/settings across arms; move replay and hashes match.

All gates are frozen before collection. A pass supports rack-belief prediction only. It does not authorize stream-mode use, search integration, a strength claim, or default/champion/promotion changes. Any strategic test requires a new design and the repository's official compute and promotion gates.

## Reproduction

From `mitsake/`, use `.\.venv\Scripts\python.exe`. Freeze/collection/prediction/scoring commands and artifacts will be recorded in the M635 freeze and result report. No M602/M603/M632/M634 game outcomes or M634 seeds may be reused. M633's stream runtime gate remains failed and closed.

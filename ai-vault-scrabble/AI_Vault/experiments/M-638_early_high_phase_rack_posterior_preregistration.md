# M638 preregistration: early high-phase action-likelihood rack posterior

**Date:** 2026-11-15. **Primary family:** Belief state, rack inference, and hidden-information modeling (changes from Compute-allocation streak 2). **Class:** fresh high-phase rack-prediction diagnostic. No strength or production claim.

## Hypothesis

At the first eligible high-bag Macondo decision in a short-horizon NWL23 game, weighting each hypothetical opponent rack by M632's frozen T6 probability of the observed play yields lower post-action rack-composition Brier loss than the existing fixed-T3 posterior. M638 tests only high phase; it does not adjudicate M635's two-phase hypothesis or make a claim about bag counts below 10.

## Fixed collection

- Collect exactly 40 fresh NWL23 games, seeds **20270923-20270962**, versus pinned Macondo v0.13.9 `SIMMING_BOT`. Alternate search seat by game index. Stop each game after at most **16 plies** (`max_turns=16`), even if the rules have not ended it. The purpose is to observe early high-bag behavior without entering the late endgame path that failed in M635.
- Preserve M635's Macondo helper context of 12 seconds, one helper thread, master seed, lexicon, ONNX runtime, EX-182 control, and repository virtualenv. Hard collection cap: 7,200 seconds. At the first helper failure, timeout, or panic, stop and retire the complete block. No replacement games, retries, conditional block, or pooling.
- Capture public transitions plus Macondo's acting rack only for later offline scoring. No agent rack labels enter state selection or prediction. Replay public board/score/bag/rack-size/terminal transitions from each initial seed.
- Select at most the first eligible search-seat state per game: at least five earlier search-seat plays; current search-seat decision follows a Macondo play; immediately preceding search action was a play using 1-6 tiles; current public bag is nonempty and **>=10**. This is the unchanged M634/M635 selector restricted to the high phase. Require at least **30 distinct game groups/states** before posterior calls or label scoring. Below 30, stop cohort-infeasible with labels unopened.
- Freeze the complete 40-game collection and hashes before label-blind state selection. Freeze selected states and prediction vectors before the separate scoring stage reads any Macondo rack label.

## Posterior calls and scoring

At every selected state, call the unchanged normalized batch `update_rack_posterior` for both arms with identical public transitions, per-state proposal seed, 64-particle budget, batch size 64, and 500ms inference cap:

1. Control: fixed T3.
2. Treatment: fixed M632 high-phase T6.

No fitting, temperature search, selector edits, proposal changes, or label-informed retries. Score actual post-action Macondo rack tile counts as normalized 27-type composition Brier. Fallbacks remain in the operational Brier metric.

## Gates and statistical analysis

- Primary endpoint: per-game treatment-minus-control Brier, averaged across states within a game; equal-weight mean across games.
- Advancement evidence: the two-sided 95% game-cluster bootstrap upper endpoint must be below **-0.00001**.
- Compute feasibility: at least 75% of each arm's calls complete within the frozen cap; operational fallbacks remain scored.
- Uniform guardrail: treatment mean Brier may not exceed the unseen-tile uniform baseline by more than **+0.00010**.
- Integrity: all 40 games reach the 16-ply cap or a legitimate earlier game end; public replay passes; at least 30 distinct selected groups; actual-rack labels withheld until prediction freeze; paired proposal seeds/settings and source hashes match.

All thresholds are fixed before collection. A pass supports only early high-phase rack prediction, not strategy, playing strength, stream-mode use, production integration, default/champion change, or EX-182 advancement. An incomplete helper block retires all seeds and leaves the predictive hypothesis unadjudicated. No strength panel is authorized.

## Provenance and reproduction

The source-level mechanism and assumptions are documented in `M-638_post_M637_research_slate.md`; no external code is copied. Freeze the dedicated 16-ply panel wrapper, source/runtime/helper/opponent hashes, collector, label-blind selector/predictor, scorer, bootstrap seed, and all data before collection. Reproduction commands and hashes will be recorded with the result. No M634/M635 data, labels, states, or outcomes may be reused.

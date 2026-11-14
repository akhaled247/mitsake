---
title: EX-279 normalized live-choice rack posterior preregistration
agent_load: optional
---

# EX-279: normalized live-choice rack posterior

**Registered:** 2026-11-06, after M-314 and seed registration, before implementation or panel execution. **Rung 13:** blocked. This is an exploration experiment; it cannot clear the ladder.

## Hypothesis

A proper normalized move-choice likelihood, calibrated on live held-out Macondo replies, will produce a more useful opponent-rack posterior than uniform sampling and the previous best-move-relative heuristic. The mechanism uses the likelihood of the observed action relative to the entire legal action set under each latent public-consistent rack. M-314 selected `tau=3` in all 20 leave-one-game-out folds and beat fixed `tau=6` and uniform-choice log likelihood on held-out games. That is model evidence only; EX-279 tests whether the resulting posterior improves playing strength at matched compute.

## Treatment package

Add an opt-in `observed_play_softmax_posterior` rack model to Rust depth-2 search:

1. Reconstruct the opponent's last public play using the existing validated board/rack/unseen transition logic. Read no hidden rack, bag order, or Macondo-private field.
2. Draw exactly 64 old-rack particles from the public unseen multiset, conditioned on containing the observed played tiles, with the existing refill-count and physical-tile feasibility rules.
3. For each particle, calculate the normalized probability of the observed play under a softmax of Mitsake static equity over **all legal plays** for that rack, with fixed `tau=3`. Use the normalized probabilities as particle likelihoods; retain the existing uniform fallback for invalid or empty support.
4. Sample depth-2 opponent racks from the resulting posterior. Keep all other search options unchanged: Rust, NWL23, depth 2, 12 `equity_score_union` root candidates, 48 requested trials, spread objective, max-score reply, legacy utility and transition, exact threshold 6, and score-sacrifice guard on.

The package changes the likelihood normalization, fixed temperature, and particle budget as one calibrated posterior mechanism. All parameters are frozen; no screen tuning. The option remains off by default.

## Comparator and compute court

Both arms use Rust and `macondo-simming`, 6,000ms per-decision end-to-end deadline with a 250ms reserve, depth 2, 12 candidates, 48 requested trials, `equity_score_union`, uniform rack allocation, spread objective, max-score reply, legacy utility/transition, exact threshold 6, and score-sacrifice guard. Control uses the current uniform opponent-rack model. Run treatment and control serially on the same seeds and seat schedule. Set `MACONDO_CGP_BOT_TIMEOUT_SIM=1200` and `PYTHONUNBUFFERED=1`.

Report total Mitsake time per decision (including posterior inference), Macondo per-decision time, deadline overruns, cap-hit fraction, requested/completed rollout trials, posterior updates/ESS/fallbacks, and panel wall. A difference in mean Mitsake search compute greater than ±5% makes the strength comparison ineligible for confirm; a fixed clock alone does not establish compute match.

## Seeds, caps, and advancement

- Paired 5-game screen treatment and control: `20266189-20266193`.
- Conditional paired 20-game exploration confirm: `20266194-20266213`.
- Conditional 5-game treatment guardrail vs `macondo-hasty-cgp`: `20266214-20266218`.
- The next fresh strength seed after all reservations is `20266219`.

Run screen arms within the two-hour per-panel cap. Proceed to confirm only if both arms complete, treatment is not crushed (mean > -40 and score rate > .15), treatment/control mean search compute is within ±5%, and correctness/parity/release gates pass. The 20-game confirm has a four-hour cap; record incomplete if exceeded and do not infer strength from partial games. The hasty guardrail is diagnostic only and runs only after an eligible screen. Retire every unused block; never recycle seeds.

Exploration interpretation is descriptive: report paired treatment-minus-control mean spread and its game-level 95% interval, score rate, W-D-L, compute and error diagnostics. No positive screen or confirm changes the champion. A rung clear still requires a separately preregistered significant-win confirm on frozen EX-182: mean spread at least +8 and 95% CI lower bound above zero.

## Gates before panels

1. Focused tests for normalized likelihood values against an independent Python full-legal-move calculation, rack multiplicity/blank correctness, legal action support, terminal score treatment, and invalid-transition fallback.
2. Rust/Python parity on fixed boards and racks, including the observed action outside the ordinary top-12 set.
3. Release build of the native extension.
4. Timing feasibility: select the earliest eligible M-314 live reply in each of its 20 games, reconstruct the corresponding before/after public views from the M-310 trace, and measure one complete 64-particle normalized-posterior update per game. Require p90 <= 6,000ms per update. If this fails, stop before any strength panel and record the package as infeasible under the authorized decision budget.
5. During panels, count inference within the 6,000ms deadline and apply the ±5% matched-compute gate.

## Falsification and known risks

Reject the strength hypothesis if the treatment screen is clearly harmful, the posterior is invalid, the timing gate fails, or the confirm (if eligible) fails to improve paired spread at matched compute. A higher log likelihood on M-310 does not guarantee better move decisions. The fitted policy uses Mitsake's static equity, not Macondo's private evaluator; the M-310 cohort is only 20 games against one opponent configuration; the 64-particle approximation can be noisy; and normalizing over all legal plays may exceed the deadline. These risks receive no exemption from the frozen gates.

## Provenance

The probability family is independently specified from M-314's public-data analysis. Macondo's [AI explainability manual](https://domino14.github.io/macondo/manual/ai-explainability.html) motivates analyzing the actually played move even outside the normal candidate cut. No Macondo/Quackle source, lexicon-derived rack tables, or private state is copied.


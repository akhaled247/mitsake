# EX-275 — direct empirical win-rate objective

**Status:** preregistered, discovery-only. **Rung:** 13, macondo-simming. **Date:** 2026-11-06.

## Hypothesis and intervention

The existing depth-2 Rust search selects its root move by mean spread even though Macondo simming selects simulated plays by win probability. Selecting by the observed win rate of the same rollout samples may better value moves whose spread distributions differ in shape, without fitting or retuning a spread-to-win conversion.

The single primary intervention is `search_depth2_objective=empirical_win_prob`. For each root candidate, compute `p_hat=(wins + 0.5*draws)/completed_trials`, where a rollout outcome is the sign of `initial_spread + trial_value`; choose the highest rate, breaking exact probability ties by the existing mean-spread value. No additional samples are drawn. Existing `spread` remains the control and default. EX-223's `win_prob` objective and all of its conversion parameters remain untouched.

## Court and compute

Use Rust for both arms, the same 12 candidates × 64 trials, `equity_score_union`, depth 2, serial move generation, a 6,000ms decision cap, and the same other EX-182-class defaults. The only arm difference is the root objective. This is an exploration court, not the promotion court. Report actual elapsed search time, completed/fallback jobs, cap-hit rate, and whether compute is matched; no result is eligible for rung promotion.

## Seed blocks and procedure

Seed registration in `docs/plan/benchmark-seeds.md` precedes this preregistration and any implementation.

- Paired treatment/control 5-game screen: `20266024–20266028`.
- Conditional paired treatment/control 20-game exploration confirm: `20266029–20266048`.
- Conditional treatment vs macondo-hasty-cgp 5-game guardrail: `20266049–20266053`.

Run arms serially with visible game output and the configured 1200-second Macondo helper timeout. Each screen is capped at 2 hours; the paired 20-game exploration confirm, if eligible, is capped at 4 hours. Replay all games actually completed with matching flags and report replay divergence. Unused conditional blocks are retired, never recycled.

## Gates and disposition

Do not run the exploration confirm if the treatment screen is crushed (mean spread ≤ −40 or score rate ≤ .15), if any correctness/parity/build check fails, or if the treatment's mean search time differs from control by more than 5%. Otherwise run the preregistered confirm and guardrail. Report mean spread with 95% CI, score rate, paired treatment-minus-control mean and CI, compute, cap hits, replay audit, and git/tree state. This exploratory result can choose the next mechanism or justify a separately preregistered EX-182 promotion-court adoption confirm only; it cannot itself clear rung 13.

## Correctness and quality checks

Before panel execution, run focused Rust tests for empirical rate and tie behavior, focused Python configuration/CLI tests, applicable Rust/Python bridge parity, and a release native build. Do not weaken, delete, or skip quality-floor tests. No full pytest run is required solely by the superseded universal iteration rule; run relevant affected tests and any quality-floor check required by repository policy. Do not run a full pytest concurrently with a panel.

## Provenance

Mechanism survey: `M-305_empirical_win_rate_survey.md`; Macondo `WinningPlay` mechanism from the M-218 survey addendum and Go Monte Carlo win-rate selection (Research Index R-48). Mechanism-level adaptation only; no GPL source, code, or data tables copied. Primary source attribution and implementation provenance will be recorded in the results memo.

## Infrastructure interruption amendment (2026-11-06)

The paired screen completed and met the conditional confirm gates. The first treatment exploration confirm attempt used seed `20266029` (complete) and began `20266030` (partial JSONL through turn 21), but its owning panel process disappeared before writing a summary JSON. No result from that incomplete panel is used for confirm inference. Seed registration records the full original confirm block `20266029–20266048` consumed and guardrail `20266049–20266053` retired. Replacement confirm seeds `20266054–20266073` and conditional guardrail `20266074–20266078` were registered before this amendment. Repeat the complete paired 20-game exploration confirm on this fresh block with the frozen settings above, within a new 4-hour combined cap; this remains discovery-only.

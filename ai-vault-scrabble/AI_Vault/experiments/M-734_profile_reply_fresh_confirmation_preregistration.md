# M734 preregistration: fresh confirmation of profile-conditioned reply policy

**Date:** 2026-11-19. **Primary family:** Opponent action/reply (family streak 1 after M733 Other). **Secondary:** Runtime, correctness, and measurement infrastructure. **Class:** fresh competitive confirmation of an unadjudicated frozen mechanism; not a promotion application.

## Question and hypothesis

Under the repository's documented Macondo rung-18 helper budget, does the frozen M704 profile-conditioned stochastic depth-2 reply policy improve paired spread for Mitsake against matching Macondo HASTY and SIMMING configurations relative to deterministic max-score replies, with the same Mitsake settings, seed schedule, and resource ceilings across arms?

**Hypothesis:** at least one frozen profile-conditioned reply arm improves equal-profile paired spread over max-score by the frozen practical threshold, without material harm against either profile, while passing integrity, legal-play, decision-cap, and registered compute-throughput gates. M732 is not evidence for or against this claim: it failed on a helper timeout/panic after explicitly overriding the SIMMING helper timeout to 12 seconds. No M732 scores, spreads, treatment contrasts, or seeds are reused.

## Fixed treatment and baseline

Use the M732 preregistered treatment set and analysis rules without modification: `max-score` (`max_score`, tau 10), `shared-t4` (`equity_softmax_stream`, tau 4; diagnostic only), `hasty-t2` (`equity_softmax_hasty_stream`, tau 10), and `simming-t6` (`equity_softmax_simming_stream`, tau 10). Against each profile, compare the three frozen stochastic arms with max-score. Hold Mitsake at Rust, NWL23, `equity_score_union`, 12 candidates, 8 depth-2 trials, legacy utility, 6,000ms rollout cap, and all other M732 panel settings. Use the unchanged M704 model artifact and frozen hashes. No model refitting or changes to SearchAgent are allowed.

Pin Macondo to v0.13.9 release commit `8a2a24b89445e52162b37ff850e2c1f944fca797`, the same verified binary/helper/ONNX/lexicon inputs as M732. Set `MACONDO_CGP_BOT_TIMEOUT_SIM=600`, matching `cgp_bot_timeout_seconds`'s repository default and the documented rung-18 long timeout; remove M732's 12-second override. Keep SIMMING threads at one and preserve every other opponent option. The 600 seconds is a helper request ceiling, not a measured per-move compute allotment. Record actual helper calls, timeouts, wall time, Macondo compute settings, and Mitsake decision time. Do not make an equal-compute claim from matching configuration alone.

## Seeds and one-shot collection

Use fresh NWL23 Macondo seeds HASTY **20296938-20296967** and SIMMING **20296968-20296997**, 30 seeds/profile, each seed paired across all four arms. Alternate Mitsake seats identically by game index. No replacements. The seed-free budget gate and all source/runtime freeze, collision audit, command validation, and reservation artifacts must pass before invoking a target seed. If any target profile block is launched and the run fails, retire all M734 seeds and do not retry or analyze incomplete contrasts.

The fixed collection wall budget is **14,400 seconds** for all eight panels; per-arm and per-game supervisor caps must be set before freeze and must not exceed the remaining global wall budget. If the exact panel cannot meet the cap in a seed-free dry run or frozen feasibility fixture, classify M734 as infeasible and do not reserve target seeds. The budget is a maximum, not a target. No helper request may outlive its supervising panel process.

## Tier gates

**Tier 1, no target seeds:** validate all four panel arms and immutable settings; prove environment selects 600s for SIMMING and 180s for HASTY; show the frozen model digest matches M704; validate worker-tree cancellation and absence of orphaned children; and exercise helper timeout/error handling on deterministic seed-free inputs. Preserve the exact helper output and source-level failure status. A timeout must terminate cleanly and produce a structured failure, never an accepted game result. No M732 outcome artifacts may be opened.

**Tier 2, fresh seed-free fixture:** use a preregistered local fixture set and fresh fixture seeds only. Run the complete arm/profile matrix with the 600s helper ceiling. Require all requested actions legal, replay integrity, no helper error/panic, no per-decision 6,000ms Mitsake cap violation, and treatment median full-trial throughput at least 0.80 of max-score. Record game count, helper runtime distribution, per-arm elapsed time, decisions, completed trials, cap hits, and worker status. Set a hard 3,600s feasibility ceiling. Any failed criterion stops M734 before target reservation. Fixtures do not enter strength analysis.

**Freeze and reservation:** freeze all source, loaded native extension, exact external binaries and data, environment, collector/supervisor/analyzer, and commands. Record hashes, the budget decision, source and seed collision audit, Tier1/Tier2 outputs, and exact eight panel commands. Reserve target seeds only after all gates pass. One-shot; no live mutable manifest reads and no outcome inspection during collection.

## Tier 3 analysis and decision rules

Use the exact frozen M732 analysis procedure: 20,000 paired within-profile seed bootstrap replicates with PCG64 seed `72820261117`, equal HASTY/SIMMING profile weight, per-arm full-trial/fallback/cap-hit/latency reporting. Compare each profile-conditioned treatment against max-score. `shared-t4` remains diagnostic-only for advancement. Require at least 29/30 complete paired seeds per profile, zero legality/replay/helper failures, no treatment-specific missing games, matching seed/seat schedules, and zero Mitsake decisions over 6,000ms.

An advancement signal requires full integrity, aggregate mean at least +8 spread points, aggregate 95% lower endpoint above zero, neither profile interval wholly below zero, zero decision-cap violations, and treatment median full-trial throughput at least 0.80 of max-score. Evidence against requires an integrity-passing, adequately powered aggregate 95% upper endpoint at or below zero with resource gates passed. Other results are inconclusive or infeasible. Even advancement is not an equal-compute result or champion promotion; the independent EX-182 court remains necessary.

## Falsification and stop conditions

The playing hypothesis is falsified for this target only if integrity, cohort, and resource gates pass and the frozen aggregate upper endpoint is at or below zero. Helper timeout/panic, panel-budget overrun, insufficient cohort, or integrity failure is infrastructure/feasibility evidence and does not adjudicate strength. Do not inspect or analyze M732 outcomes, reuse retired seeds, alter thresholds, change Macondo budgets after seeing results, tune on M734 data, or change production defaults/champion/EX-182.

## External provenance

The repository's [`benchmark-opponents.md`](../../../docs/plan/benchmark-opponents.md) documents rung 18 as a long-timeout (600s default) CGP opponent. The local `scrabble_engine/macondo_opponents.py:cgp_bot_timeout_seconds` selects 600s for SIMMING profiles absent an override; M732's frozen collector explicitly set 12s. Official Macondo v0.13.9 source explains the observed failure path: [release](https://github.com/domino14/macondo/releases), [versioned Go module](https://pkg.go.dev/github.com/domino14/macondo@v0.13.9/ai/bot). Source was read for diagnosis only; no Macondo code is copied.

# M593 preregistration: candidate-aware trial-budget compensation

**Date:** 2026-11-13. **Class:** mechanism-isolation plus bounded 5-game-per-arm screen.

## Evidence and hypothesis

M592?s 20-pair E4+S8 comparison did not confirm a strength gain (paired spread +20.15; 95% CI [-25.4,+63.0]). Treatment completed 15,403 full depth-2 trials versus 20,418 for control over 244 decisions, with shorter decision-weighted search time (577.6ms vs 699.1ms). Existing telemetry does not expose root count under the default allocator. Source inspection shows `equity_score_union` can return the union of top 12 equity and top 12 score actions, whereas E4+S8 returns at most 12. With eight requested trials per root, a fixed per-root trial count does not transfer the narrower pool's saved capacity into more sampling of retained candidates.

Hypothesis: setting per-root trials to `ceil(12*8/N)` for an E4+S8 pool of N roots (target 96 root-trials/decision) preserves candidate identity/order while increasing completed work by at least 15% over fixed-8 E4+S8 under the same 800ms effective search cap. This may recover decision quality; strategic benefit remains unproven.

## Treatment arms

Use the same five NWL23 seeds 20270208?20270212 in all arms, pinned Macondo v0.13.9 SIMMING_BOT, identical helper settings, one thread, 24s helper cap, depth 2, eight base trials, 12 requested candidates, 1200ms rollout and total decision caps, 400ms reserve, cooperative movegen, warmup, `max_score` reply, legacy utility, and EX-182 endgame settings. Arms: (A) control `equity_score_union`; (B) fixed E4+S8 `equity4_score8`; (C) adaptive E4+S8 `equity4_score8_budget96`. Only pool/trial-allocation mechanism changes. Run sequentially, 5 games/arm, 2-hour combined maximum. No retries or replacement seeds.

For C, N is the deduplicated ranked E4+S8 root count after the configured 12-root cap. Effective requested trials per root are `ceil(96/N)`; total requested root-trials are between 96 and 107 for 1<=N<=12. For N=0, preserve the engine?s existing no-play fallback. The candidate set and order must match B exactly.

## Primary mechanism metric and gate

Primary: completed full depth-2 trials per Mitsake decision, arm C versus B. The mechanism passes if C improves the mean by at least 15%, has greater median full-trial count, candidate IDs/order match B on correctness fixtures, and there are zero >1200ms decisions. Also report roots/decision, requested root-trials/decision, full/fallback calls, movegen interruptions, effective cap, search wall time, and per-arm game outcomes descriptively. The five games are not a strength test; no significance or promotion inference. If the mechanism gate fails, do not run a larger adaptive-policy confirmation unchanged.

## Falsification and limits

The mechanism is falsified for this budget if requested trial counts are not preserved by the native and Python paths, candidate roots/order differ from fixed E4+S8, or completed work fails the registered +15% gate despite intact clocks. A positive work result does not prove stronger play. If all three panels fail any integrity gate, compare no outcomes. Keep production defaults and champion unchanged. A future rung decision still requires the separate exact EX-182 promotion court (mean spread >=+8 and 95% CI lower >0).

## Reproduction

Implementation, tests, release extension, panel commands, analysis, and frozen hashes will be recorded in `M-593_implementation_freeze.json` before the first panel.

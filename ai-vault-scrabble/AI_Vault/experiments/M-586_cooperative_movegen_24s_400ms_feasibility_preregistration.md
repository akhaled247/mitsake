# M586 preregistration: cooperative move-generation deadline feasibility

**Date:** 2026-11-13. **Class:** bounded timing/mechanism feasibility; no action-policy or strength analysis.

## Hypothesis

M585's sole 1,200 ms decision overrun was inside a 1,223.587 ms native search call, while root generation took only 1.268 ms. A 400 ms reserve alone did not bound that long native call. The cooperative move-generation deadline can interrupt expensive nested move generation within a depth-2 search. M577 previously showed that this mode reduces completed trials, so the present question is strictly whether it prevents long decision overruns while returning legal moves.

Prediction: with cooperative movegen enabled, ten fresh full games complete with zero decisions over 1,200 ms, no illegal action or helper failure, and unchanged 24-second Macondo cap. If no cooperative interruption occurs in the cohort, timing feasibility may pass, but the proposed interruption mechanism remains unobserved. If a deadline interruption occurs, every returned Mitsake action must remain legal. Any overrun, invalid action, truncation, helper failure, or timeout falsifies the strict feasibility prediction.

## Frozen cohort and treatment

- Ten fresh NWL23 games on seeds 20270088–20270097 against pinned Macondo v0.13.9 `SIMMING_BOT`.
- Macondo helper: cgo-1p2, one thread, deterministic master seed, 24-second cap. Preserve the M585/M584 EX-182 panel settings and 400 ms decision reserve.
- Single treatment change from M584: enable `--search-cooperative-movegen-deadline`. This activates cooperative movegen and the M583 complete-root fallback on root interruptions. No other search or clock setting changes.
- Require 10/10 terminal games, zero truncations/helper failures/panics/illegal actions, zero Mitsake decisions over 1,200 ms, exact seeds and telemetry, and <=3,600 seconds. No retries/replacements.
- Report only timing, game/turn integrity, legal-action status, hash and interruption counts. Do not inspect game outcomes/spreads or compute action-support/strength metrics.

## Falsification and interpretation

Any deadline overrun falsifies the strict feasibility prediction for this cohort. A clean timing pass with zero observed cooperative interruptions is only a feasibility result and does not validate the proposed mechanism. A pass with observed interruptions and legal choices demonstrates the interruption path is operational under live-game clocks, not that it improves playing strength. The prior M577 completed-work loss remains relevant; this test makes no throughput or strategic claim. The option and M583 fallback remain disabled by default. No champion or EX-182 promotion changes.

## Reproduction

Freeze the exact M584 panel command with the fresh seed block, ten games, M586 output names/ID, 400 ms reserve, and `--search-cooperative-movegen-deadline`. Freeze the preregistration, current Rust/Python extension, helper/data, and seed ledger hashes before launch. Retire all ten seeds on any integrity failure.

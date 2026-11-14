# M-338 preregistration: split residual trial-body time

## Question and hypothesis

M-337 found opponent reply selection/generation uses a median 50.48% of depth2_trial_value time and is not consistently dominant. Does rack/bag preparation or post-reply state transition and value work dominate the remainder?

H338a: pre-reply rack/bag setup accounts for >=60% of non-reply trial-body time on at least16/20 positions. H338b: post-reply state/score work accounts for >=60% on at least16/20. If neither reaches that threshold, classify as mixed rather than force a single dominant phase.

## Instrumentation and baseline

Add opt-in, non-overlapping accumulators inside `depth2_trial_value` for (1) pre-reply setup: bag reset/subtraction, rack reconstruction, board/mask copies, and own refill preparation before the first response; (2) reply generation, retaining the M-337 timer; (3) post-reply transition/value work: applying the reply, updating masks/racks/scores, and subsequent-ply logic. Preserve total trial-body timer. Do not change RNG, branch conditions, candidate ordering, score values, or cap checks. Profiling remains disabled by default.

Use M-336 as same-state fixed-work baseline, and M-337 as the previous opt-in instrumentation baseline. Use the 20 local states, 12 candidates, `trials=8` per candidate, cap=60,000ms, one warmup plus two identical-RNG measured calls per state. Run locally in release mode; total wall cap five minutes.

## Gates

Quality: 20/20 complete, same action as M-336 on every state, no cap hits, aggregate work count stable within state, finite nonnegative stage totals, setup+reply+post-reply <= trial-body plus 2ms, paired median call overhead <=10% vs M-336. A failure invalidates stage-share conclusions.

Primary: calculate each state's median phase times and divide setup and post-reply by (trial body - reply time). Support H338a or H338b independently if that phase is >=60% on >=16/20. If neither passes, classify mixed/inconclusive. No artificial complementary-share falsification threshold is used.

## Scope and limits

This is a mechanism/runtime diagnostic only. It uses no strength seeds, makes no strength claim, and cannot establish that reducing any phase improves playing strength. Positions are reused only for controlled attribution. No production defaults or promotion criteria change.

Registered 2026-11-07 before M-338 code/results.

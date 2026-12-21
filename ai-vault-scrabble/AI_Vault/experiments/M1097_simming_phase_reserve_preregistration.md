# M1097: phase-aware SIMMING exact slice feasibility

Status: prospective seedless diagnostic only. No match seed is reserved by this document.

## Question and frozen route

Can pinned Macondo v0.13.9 `SIMMING_BOT` complete useful bag-empty endgame analysis with a larger slice of a 60-second cumulative game clock, while ordinary turns retain the historical 2.5-second context cap and a cancelled exact search falls back to a separately bounded legal completed-work policy?

Use two complete actor-only public decision views from the M1074 durable trace, chosen before invocation: seed 20301614/game 1/turn 19 (58-point gap; bag empty) and seed 20301612/game 1/turn 21 (65-point gap; bag empty). These are diagnostic views, not new games or hidden-world samples. Both exact calls start with a simulated 60-second actor bank. The prospective exact cap is `min(20 s, max(0, remaining - 15 s))`; cap is strictly less than remaining time. The 15-second reserve is cumulative game-clock headroom. A proof is usable only if helper telemetry has no context error, the chosen line is legal, and no fallback or parse failure occurred. Capped proof output is never accepted as a move.

For the no-proof branch, run pinned `SIMMING_BOT_NO_EG` with a 2.5-second context cap and accept only one legal emitted rank-1 choice with positive completed iterations. If it does not meet all conditions, the route is not ready for games. Ordinary non-bag-empty SIMMING retains its frozen 2.5-second cap and completed-iteration/rank-1 validation. A seedless ordinary control and exact action legality are required before any feasibility pair.

## Limits and decision

This screen tests solver completion and operational fallback only; it cannot establish strength. A successful exact proof on at least one difficult archived view, plus valid capped fallback on every unproven view and ordinary control, permits preparation of exactly one fresh seat-swapped feasibility pair under the same 60-second cumulative clock. Any illegal action, missing metric, context-capped exact action accepted as proven, failed fallback, or clock-reserve violation blocks reservation. Preserve M1079's retired 2.5-second protocol and all prior seed dispositions. M1038 remains held.

## Prospective disjoint extension (stage 2)

Stage 1 completed with no uncancelled proof at 20 seconds on either frozen view. Before a further call, extend only the seedless diagnostic to one disjoint, already archived public view: M1074 seed 20301607/game 1/turn 21, bag empty, rack `ERR`, scores 331–384, opponent rack size 3. Give this exact call at most 45 seconds from a simulated 60-second actor bank, preserving at least 15 seconds. If capped, test `SIMMING_BOT_NO_EG` as the legal static fallback described by pinned Macondo source; it is accepted only as fallback, never as completed search or exact proof. There is still no new game seed or match invocation in stage 2. The feasibility-pair gate from the prior section remains: at least one uncancelled legal exact result, plus legal ordinary capped completed-work choice and legal fallback for capped exact cases.

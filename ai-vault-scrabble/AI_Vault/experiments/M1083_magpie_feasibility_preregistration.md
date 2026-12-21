# M1083 MAGPIE feasibility pair preregistration

**Status:** preregistered, before fresh seed invocation. **Purpose:** adapter feasibility only; the two-game outcome cannot support a strength claim or champion change.

## Frozen route

- Opponent: MAGPIE v0.2.0, official Windows x64 release SHA-256 `265bab7140c1d3a36e2260f4f3a19b236926a61557611f59d73532c93cbad40c`, source tag commit `ee66d1627a30082281916c3d7d90c05f67689d8f` (GPL-3.0). Local NWL23 KWG/KLV2 and English tile distribution only. Local 20-game sparse win percentage table SHA-256 `a13fc0790b13962cbf20e729dd2dcfb5d6bde673d76eab33d61113a98e6e5b5c`; feasibility-only, not a legitimate strength table.
- Adapter: `mitsake/scripts/m1083_magpie_feasibility.py`, frozen SHA-256 `af9ec725b464ca85af93a1bce6673c135f6ebfb325aca704d0fa6fa82f6bb551`. Focused adapter tests: 5 passed. MAGPIE's `simulate -` samples its opponent rack from unseen tiles when the bag is nonempty; the adapter provides no actual hidden rack and disables inference. Only at bag count zero, where public deductions uniquely determine the rack, may that rack be supplied to exact `endgame`.
- Pair: one fresh seed, two complete games with seats swapped, current Mitsake champion (depth 1, six candidates, four trials, legacy/max-score rollout, four native workers) versus MAGPIE (four threads). Each side receives a 60,000 ms cumulative decision wall budget per game. Charge from agent choose entry through parsed action; both processes are resident before clocks start, with setup wall separately logged. MAGPIE ordinary simulation cap 0.35 seconds/turn, bag-empty exact cap 1.0 second. W/D/spread are descriptive only at this sample size.
- Required durable outputs: JSONL pre-move public views and decisions, JSON summary, independent trace audit. No private opponent rack values may be written. Verify legal continuity, move application, side/score/bag transitions, seat swap, clock totals and no cap/forfeit; require completed-iteration provenance for sampled decisions and finished exact provenance when the bag is empty. Any integrity failure stops inference and leaves the invoked seed retired. Consume the seed only after both complete games and successful summary/audit.

## Seedless gates already passed

The pinned executable and assets were verified; ordinary, blank, through-tile, reachable pass and bag-empty exact actions were legal. The exact CLI seat-swap smoke on local seed 744206 completed both games, auditing 52 turns, 26 MAGPIE turns, three exact completions, 13 through-tile actions, two blank actions and zero hidden-state fields. Per-game charged wall (MAGPIE/champion) was 9,570.661/2,067.449 ms and 11,753.987/716.915 ms; no forfeits. These checks establish route feasibility only.

## Invocation and disposition

Invoke the frozen runner exactly once with fresh seed `20301638`, writing `M1083_magpie_progress.jsonl` and `M1083_magpie_summary.json` alongside this artifact. No retry or replacement seed. Mark `CONSUMED` only after both games and summary plus independent audit pass; otherwise retain `INVOKED_RETIRED`. No strength inference, promotion, or M1038 change.

## Frozen outcome

Both seat-swapped games completed by playout, with no forfeits: champion won the game with MAGPIE in seat 1, MAGPIE won the game with MAGPIE in seat 0 (1-1). Charged MAGPIE/champion decision wall was 10,939.175/1,780.959 ms and 7,197.242/876.148 ms; cumulative totals 18,136.417/2,657.107 ms, each below the same 60,000 ms cap. Independent audit passed 49 public turns (25 MAGPIE), three finished bag-empty exact searches, ten through plays, four blank plays and zero hidden-state fields. The result is feasibility evidence only; actual resource use differed materially and the local sparse win table is not a credible strength asset. Seed 20301638 is CONSUMED after successful summary and audit.

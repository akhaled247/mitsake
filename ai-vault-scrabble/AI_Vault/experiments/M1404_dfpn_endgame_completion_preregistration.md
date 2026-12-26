# M1404 preregistration — DFPN completion under a fixed local proof clock

## Question and hypothesis

Does the existing native DFPN W/D/L solver complete meaningfully more small bag-empty positions than the existing bounded alpha-beta W/D/L solver under the same 100 ms per-call budget? M1391 found only 4/10 eligible states proved by alpha-beta, so a complementary search method may increase exact terminal coverage. This is a solver feasibility screen, not a label-correction or playing-strength claim.

## Cohort and controls

Generate 300 fresh deterministic M1122-style local self-play games from seeds 140410001–140410300. Use the same top-2/top-4/top-8 policy schedule as M1391. Select each game's first unfinished bag-empty state. The position is eligible only when the combined racks contain at most 10 tiles. Run both existing native solvers on an identical copy of each eligible state, each with a 100 ms budget, `root_player=game.turn`, and maximum combined rack size 10. DFPN node limit is fixed at 100,000. Alternate solver invocation order by seed parity. Do not retry timeouts or alter caps.

First select the smoke game as the first eligible bag-empty state among the fixed excluded seed sequence 140419999–140420098, in ascending order. Eligibility depends only on unfinished bag-empty status and combined rack size, not solver output or terminal outcome. Confirm both solvers invoke on that same state, respect the shared cap, return a legal move when a move exists, and agree on W/D/L whenever both complete. Stop on any category disagreement or runner/protocol error. No smoke position or preceding ineligible smoke game enters the cohort.

## Measurements and fixed decision rule

Record per eligible game only eligibility, completion, exact category when proven, elapsed milliseconds, node counts, and order. Never serialize boards, racks, moves, tile identities, or hidden state. Report eligible count, completion counts/rates, paired completion differences, completion-time median/p95, node-count summaries, timeouts, and category disagreements. Incomplete categories remain unknown.

Advance to an implementation/decision-value investigation only if at least 20 states are eligible, DFPN's paired completion rate exceeds alpha-beta by at least 0.15, and there are zero category disagreements among states where both complete. Otherwise close as infeasible or no advance. No model fitting, strength inference, production changes, or official benchmark seeds.

## Integrity

All self-play and solving remain local with NWL23. Preserve completed per-game progress and exact runner/source hashes. Fresh seed blocks are disjoint from M1391's 139100101–139100200. Bootstrap or match seeds are not used. Initial preflight found seed 140419999 exceeded the rack limit; no solver was invoked and no main-cohort game was run. This prospective protocol clarification fixes smoke eligibility before any comparative result.

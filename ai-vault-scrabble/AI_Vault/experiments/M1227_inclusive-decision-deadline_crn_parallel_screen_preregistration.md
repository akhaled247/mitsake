# M1227 inclusive decision deadline with paired sampling and parallel movegen

**Class:** frozen-position equal-whole-decision-wall decision-quality diagnostic. No games, official seeds, or strength inference. Registered on a fresh local seed block after M1226's smoke established the remaining outer-root wall gap.

## Hypothesis and source change

M1224/M1226 both showed repeatable legal actions and a complete-work advantage for the combined treatment, but their serial smoke arm exceeded 6.25s because root generation was outside the depth-2 cap. M1042's cooperative deadline improves inner movegen but retains that root-generation boundary. M1227 uses the existing `total_decision_deadline_ms=6000` interface with a 15ms reserve on both arms, which makes native search include root generation in its deadline origin. That yields a dynamic remaining cap. The only source change is to let the M1016 parallel-inner eligibility guard accept a positive dynamic cap <=6000ms when `include_root_gen_in_cap` is true; existing fixed-cap eligibility remains unchanged otherwise. No evaluation/search policy changes.

## Fresh fixtures and court

Smoke `12270001`; 12 fixtures `12270007, 12270017, ..., 12270117` (step 10), four deterministic greedy plies, bag >=7. Exact numeric-token collision scan found none at registration. Exclude M1222-M1226 fixture blocks. Local fixture seeds only, not match seeds.

Both arms use Rust SearchAgent with `candidates=12`, `trials=64`, `rollout_depth=2`, `rollout_depth_ms_cap=6000`, `total_decision_deadline_ms=6000`, `search_decision_deadline_reserve_ms=15`, cooperative movegen, equity-score union, score inner eval, spread objective, legacy transition, max-score replies, uniform allocator, exact threshold 6, one root worker, same position/search seed. Control has serial inner movegen and independent full-shuffle opponent racks. Treatment additionally enables CRN paired samples, native partial opponent-rack draw, and parallel inner movegen. All other options match.

Record the actual union root cardinality and digest (1-32), require identical roots and legal repeatable actions across both arms/repeats, and require all four smoke call walls <=6.25s before the 12-position screen. Cap hits/fallbacks are valid clocked outcomes and must be reported. No equal fixed-work requirement.

## Decision proxy and gates

Per fixture, evaluate each selected root on the same 32 unseen opponent-rack holdouts with the existing legacy depth-2 oracle over the same root union. Regret is best root mean minus selected-root mean. Primary is control regret minus treatment regret; use 10,000 position bootstrap resamples. Alternate arm order by fixture and repeat each arm with the same search seed. Persist root count/hash, actions, complete/fallback trials, cap hit, whole-call wall and process CPU.

Advance only if all integrity checks pass, at least 3/12 actions change, mean held-out regret reduction >=0.50 points/view with bootstrap lower bound >0, early and middle six-position means >=0, aggregate treatment full trials per end-to-end wall-second >=1.50x control, and p90 of all end-to-end calls <=6.25s. This remains a local proxy/efficiency screen; a pass only authorizes a separately registered fresh-seed serious-opponent comparison. No default changes.

Any smoke failure stops before screen. Any screen integrity/effect/throughput gate failure closes this package. No tuning, threshold changes, or seed reuse.

# M1226 cooperative depth-2 deadline with paired sampling and parallel movegen

**Class:** frozen-position equal-wall decision-quality diagnostic. No matches, official seeds, or strength claim. Fresh route registered after M1225's pre-search native profile rejection. This clarification is committed before any M1226 fixture invocation; fixture IDs and outcome gates are unchanged.

## Rationale

M1224 found a one-fixture throughput signal but failed its whole-call wall preflight. M1225 mistakenly set `total_decision_deadline_ms`, causing a dynamic remaining cap that the native M1016 eligibility guard rejects. Source review of M1042 shows the validated design is `search_cooperative_movegen_deadline=True` with the normal 6000ms depth-2 cap; native search derives a 15ms finalization reserve internally. The cap starts after outer root generation, as in M1042, and cooperative inner movegen shares the cap origin. M1226 applies this existing clock path symmetrically; no search algorithm or evaluation behavior changes. No 5985ms native cap value is added.

## Fixtures and arms

Smoke fixture `12260001`; 12 local fixtures `12260007, 12260017, ..., 12260117` (step 10), four deterministic greedy plies each, bag >=7. Exact numeric-token scan found no collision at registration. M1222-M1225 fixture seeds are retired and excluded. These are local state-generation seeds, not match seeds.

Both arms: Rust SearchAgent; candidates 12, trials 64, rollout depth 2, depth-2 cap 6000ms; `search_cooperative_movegen_deadline=True` (native 15ms finalization reserve); no total-decision deadline; equity-score union, score inner eval, spread objective, legacy transition, max-score replies, uniform allocator, exact threshold 6, one root worker, same view and search seed. Control has serial movegen and independent full-shuffle racks. Treatment enables paired trial samples, native partial opponent-rack draw, and parallel inner movegen. No other settings vary.

Record root-union cardinality and digest (1-32); require root-set parity across arms and repeats, legal repeatable actions, active treatment flags, and all four smoke calls <=6.25s end-to-end before the 12-position run. Normal cap hits and depth-1 fallbacks are measured, permitted, and retained as outcomes. No equal fixed-work requirement.

## Measures and gates

For each position evaluate both chosen actions on the same 32 unseen opponent-rack holdouts with the legacy depth-2 oracle over the same roots. Primary proxy: control held-out spread regret minus treatment regret. Use 10,000 position bootstrap resamples for 95% interval. Alternate arm order by fixture; repeat same seed per arm. Persist root count/hash, actions, full/fallback trials, cap hits, end-to-end wall and process CPU.

Advance only if all root/action legality and repeatability checks pass, >=3/12 actions change, mean regret reduction >=0.50 points/view with bootstrap lower bound >0, early and middle six-position means are nonnegative, treatment completes >=1.50x control full trials per end-to-end wall-second in aggregate, and p90 of all arm calls <=6.25s. This is a local decision proxy and compute-efficiency gate only; passing authorizes a separate fresh-seed serious-opponent comparison and cannot change defaults.

Smoke failure stops before screen. Any later integrity/effect/efficiency failure closes the combination. No fixture reuse, tuning, or criterion changes.

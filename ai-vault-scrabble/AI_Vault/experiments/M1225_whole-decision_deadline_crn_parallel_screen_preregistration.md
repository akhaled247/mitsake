# M1225 whole-decision deadline with paired sampling and parallel movegen

**Class:** frozen-position equal-wall decision-quality diagnostic. No matches, official seeds, or strength claim. This route uses fresh local fixtures and is preregistered after M1224 failed its smoke wall guard.

## Rationale

M1224's smoke on a fresh 12-root view had repeatable legal actions and activated all three treatment mechanisms. The serial arm hit its search cap after 555 full trials; the treatment completed 768 in 4.153s. At least one repeated serial end-to-end call exceeded the 6.25s smoke guard, so no position screen ran. M1042 previously validated an opt-in absolute total-decision deadline with a 15ms finalization reserve and cooperative movegen; it bounded whole root wall to 1200.22ms at a 1200ms deadline in its preregistered profile. M1225 asks whether that existing clock-origin package, applied symmetrically, gives the two sampling/movegen arms a valid equal whole-decision budget and whether treatment's extra completed work improves decisions.

## Frozen arms and fixtures

Smoke `12250001`; 12 local fixture seeds `12250007, 12250017, ..., 12250117` (step 10), each four deterministic greedy plies, bag at least seven. Exact numeric-token repository scan found no collision at registration. M1222-M1224 local fixture blocks are excluded. These are not match seeds.

Both arms: Rust SearchAgent, `candidates=12`, `trials=64`, `rollout_depth=2`, `rollout_depth_ms_cap=6000`, `total_decision_deadline_ms=6000`, `search_decision_deadline_reserve_ms=15`, `search_cooperative_movegen_deadline=True`, equity-score union, score inner eval, spread objective, legacy transition, max-score replies, uniform allocator, exact threshold 6, one root worker, same view and search seed. Control is serial and uses independent full-shuffle opponent racks. Treatment enables paired samples, native partial opponent-rack draw, and parallel inner movegen. No other features vary. Whole-decision deadline origin and reserve are identical across arms.

Requested `candidates=12` is the top-k for each constituent shortlist; record the deduplicated union's actual root count and digest (1-32). Root set must be identical in both arms and repeated calls. Actions must be legal and repeatable. Smoke must activate all three treatment flags, preserve root parity and meet the 6.25s maximum end-to-end wall for each of four calls before the 12-position screen starts. Cap hits and depth-1 fallbacks are measured and permitted under the shared clock; no fixed-work requirement.

## Measures and advance gates

Per position, evaluate each selected move on the same 32 independently seeded unseen-rack worlds with the unchanged legacy depth-2 trial-value oracle over the same root union. Regret is best root mean minus selected-root mean; primary is control regret minus treatment regret. Use 10,000 position bootstrap resamples for the 95% percentile interval. Alternate arm order by fixture, and repeat each arm with the same search seed to verify action stability. Persist root-set digest/cardinality, actions, full/fallback trials, cap hit, end-to-end wall, process CPU, and phase.

Advance only if all roots/actions are legal and repeatable, at least 3/12 selected actions change, mean regret reduction is at least 0.50 points/view with bootstrap lower bound >0, early and middle six-position means are nonnegative, treatment completes at least 1.50x control full trials per end-to-end wall-second in aggregate, and p90 of all end-to-end arm calls is at most 6.25s. This is a local proxy and compute-efficiency screen only. Passing authorizes a separately preregistered Macondo/serious-opponent comparison under matched game-total thinking clocks; no default change.

Any smoke failure stops before screen. Any screen integrity/effect/efficiency gate failure closes the combination. No criterion changes, retuning, or fixture reuse. Persist every completed position and any error before stopping.

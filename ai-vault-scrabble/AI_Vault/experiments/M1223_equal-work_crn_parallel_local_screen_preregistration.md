# M1223 equal-work paired racks plus parallel inner movegen

**Class:** frozen-position depth-2 decision-quality and latency screen; no games, official match seeds, or strength inference. Registered before new fixture generation or `SearchAgent.choose` calls.

## Rationale and question

M-1005 independently found that common trial racks plus native partial opponent-rack draws reduced held-out spread regret by 0.535 points/view at 12x64, with 0.873 wall ratio. M-1016 independently found parallel inner movegen reduced fixed-work wall geomean to 0.616, with 12/12 repeatable actions. M1222 attempted to combine both while raising work to 96 trials. Its smoke stopped: the `equity_score_union` pool contained 16 roots on the fixture (the requested value 12 limits each constituent top-k, not the union); the 96-trial arm hit its clock and failed complete work. No held-out values were evaluated.

M1223 asks whether combining the two retained opt-in mechanisms at **equal 64 trials/root** improves held-out decision quality while lowering whole-decision wall time. Requested candidate count remains 12 for each equity and score shortlist. The deduplicated union root count is measured per fixture, must be identical between arms, and is not assumed to equal 12.

## Arms and fixtures

Smoke fixture: `12230001`. Development fixtures: `12230007, 12230017, ..., 12230117` (12, step 10). These are local game-generation seeds, not match seeds. Four deterministic `GreedyAgent` plies; decision must have at least seven bag tiles. Exact seed-token scan found no repository collision at registration time. M1222 fixtures are retired and excluded.

Control: Rust SearchAgent; `candidates=12`, `trials=64`, serial inner movegen, independent full-shuffle opponent racks. Treatment: same root court and work; `pair_trial_samples=True`, `search_native_partial_opponent_rack=True`, `search_depth2_parallel_inner_movegen=True`. Both: `equity_score_union`, score inner eval, spread objective, legacy transition, max-score replies, uniform allocator, one root worker, 6000ms decision cap, exact endgame threshold 6, same state and search seed. No other feature changes.

For each fixture require same nonempty root candidate set in both arms, root count 1-32, legal selected actions, stable repeated action digests, exactly `64 * root_count` completed full depth-2 trials per arm, zero depth-1 fallback and no cap hit. Smoke must prove treatment flags active and both arms complete the registered work within the 6000ms wall cap before the 12-position screen is permitted.

## Held-out decision measure and gates

On each position, evaluate both selected actions against the same 32 independently seeded unseen opponent racks using the unchanged legacy depth-2 trial-value oracle over the same deduplicated `equity_score_union` roots. Position regret is the best root mean minus selected root mean. Primary effect is control regret minus treatment regret; bootstrap resamples positions (not racks) 10,000 times for a 95% percentile interval. Report each root count, candidate-set digest, repeated actions, completed/fallback trials, cap, wall and process CPU. Record early/middle means (four positions each) and action changes.

Advance only if all integrity gates pass, at least 3/12 selected actions change, mean held-out regret reduction is at least 0.25 points/view with bootstrap lower bound above zero, early and middle phase means are nonnegative, median treatment/control wall ratio is at most 0.95, and p90 ratio is at most 1.10. These are local proxy gates only; passing authorizes a separately registered fresh-seed opponent comparison and cannot change a production default.

Any smoke failure stops before the 12-position screen. Any screen integrity/effect/cost gate failure closes the combination; no tuning or criterion changes on these fixtures. No source/default promotion follows this screen. A new external-strength route must measure game W/D/L as primary, signed spread as secondary, and full-game thinking time under matched fair clocks.

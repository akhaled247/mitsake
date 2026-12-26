# M1381 preregistration — empirical terminal WDL objective on actual competitive public roots

## Question

M1372's current depth-1 spread policy finished 228-0-234 against Macondo SIU go auto despite mean spread +14.251. On fresh public positions from that actual panel, does the existing depth-2 `empirical_win_prob` objective improve terminal match points over depth-2 `spread` at identical candidate support, trials, and clock? Current production depth-1 is a fixed reference to separate objective effects from the added depth.

## Root cohort and privacy

Use only `public_view_before` from M1372 completed SearchAgent decisions (`player == search_seat`) with public bag count 7–30. Group by M1372 source seed cluster. Exclude cluster seed 20303149 because one initial public turn record was visible in an out-of-bound OpenCode manager session. Read only public board, acting rack, unseen multiset, score, player, bag, opponent rack size, endgame mode, and consecutive-zero count; ignore all actual opponent-rack and remaining-bag fingerprints, terminal outcomes, and post-root fields for cohort selection and action choice.

Before the experimental cohorts, reserve one smoke root: for each cluster keep the public decision with the smallest SHA256 of `M1381|smoke|seed|turn_index`; choose the cluster with the smallest SHA256 of `M1381|smoke-cluster|seed`, excluding seed 20303149. Run all three policies on this public root without outcomes, then exclude its cluster from pilot and confirmation. The smoke uses engine RNG seed 138109999.\n\nAssign each eligible public root to one of four strata by bag count (7–14 / 15–30) and acting score margin (lead/tie / trailing). For each seed × stratum, keep the row with the lexicographically smallest SHA256 of `M1381|seed|turn_index|stratum`. Within strata, order seed clusters by SHA256 of `M1381|cluster|seed`. Select 6 unique clusters/stratum for the 24-root pilot, then 24 new unique clusters/stratum for the 96-root confirmation; never select a second root from any cluster. If any stratum lacks its frozen quota, stop before policy evaluation and report infeasibility.

Reconstruct roots strictly from the public view. Use three policy arms on each root: (A) current 6×4 depth-1 SearchAgent; (B) 6×4 depth-2 SearchAgent with `depth2_objective=spread`; (C) same depth-2 configuration with `depth2_objective=empirical_win_prob`. Set the same 1,800ms native cap, exact-endgame threshold 6 (inactive for selected roots), equity top-six pool, max-score reply, uniform independent rack sampling, no exact-endgame override, and score-sacrifice guard for all arms. Use the same per-root PRNG seed across arms. Validate each returned action is legal and within equity top-six; record complete wall time and full calls. No source/default change.

## Pilot and confirmation

Pilot uses the 24 selected public roots only. Lock all three actions before any continuation. Do not draw hidden worlds or inspect outcomes. Advance if all 24 complete, C differs from B on at least 4 roots, and all three policies have p95 <=2,000ms and max <=2,050ms. Otherwise stop before outcomes.

For the 96 distinct confirmation roots, lock all three actions and audit the lock before evaluation. For each root, create four independent hidden worlds by sampling opponent rack and bag without replacement from the public unseen multiset. Apply all three fixed actions to the same world and finish each branch with the same frozen static-equity rank-one continuation and common continuation RNG. Save only public root hash, action hashes, score differences, W/D/L categories, and elapsed time; never serialize sampled tiles or order.

Fresh engine RNG seeds: smoke 138109999; pilot 138110000–138110023; confirmation 138120000–138120095. Fresh hidden-world seeds: 138130000–138130383. Bootstrap seed 138140001, 20,000 source-cluster resamples. These do not invoke official match seeds.

## Measures and gates

Primary is C-minus-B mean match points, averaged within each of 96 root clusters over its four worlds, then across roots; report 95% cluster bootstrap CI. Secondary: C-minus-A and B-minus-A MP, W-D-L transitions, spread delta, policy action-change counts, p50/p95/max root wall, actual completed full calls, cap/partial counts, and estimated game-total chooser work using the M1372 observed 12.307 SearchAgent decisions/game. Advance only if C-minus-B is at least +0.02 MP/root and its CI lower bound is above zero. This is a local fixed-continuation screen; passing only permits a separately preregistered serious-opponent comparison, never a champion default.

No tuning, root replacement, outcome-based exclusion, or criterion changes after the action lock. M1372 final outcomes are not used to select roots. No external opponent games or official seeds in M1381.



## Amendment 01 — activation adapter failure before action search

The first M1381 smoke invocation stopped before any policy action search: `native_rank_search_candidates` returns a list of `Move` objects, while the adapter attempted tuple unpacking. No root action, terminal world, or outcome was produced. The attempted engine RNG label 138109999 is retired. The adapter now consumes the returned moves directly; the smoke label is replaced with fresh 138150001. Pilot, confirmation, thresholds, roots, and world seeds are unchanged. The amended script and preregistration are refrozen before the fresh smoke.

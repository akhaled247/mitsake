# M1382 preregistration — marginal terminal value of depth-2 reply search

## Question

On fresh actual-Macondo public roots, does production support searched through a second reply ply (depth 2, spread objective) improve terminal match points over current production depth 1 when both use the same top-six support and four trials?

## Cohort and policies

Use the 96 M1381 confirmation root clusters from its preregistered deterministic M1372 public-state selection. These clusters were selected before the M1381 pilot and were not passed to any policy, action comparison, or terminal evaluator. Exclude M1381's smoke and pilot clusters and the OpenCode-exposed M1372 cluster 20303149. A source hash and exact public root hashes must match; require 24 clusters per bag/margin stratum, 96 total, and no duplicate source cluster.

Arm A is current depth-1 6×4 SearchAgent; arm B is depth-2 6×4 with `depth2_objective=spread`. Both use identical equity top-six support, max-score reply, uniform independent rack sampling, 1,800ms cap, exact-endgame threshold 6 (inactive at bag >=7), current score-sacrifice guard, and same per-root RNG seed. Run and validate both actions for all 96 roots before any hidden-world draw. Each chosen action must be legal and within top six. Clock gate: all roots complete; p95 <=2,000ms and max <=2,050ms for both arms. Failure stops before terminal scoring.

M1381's 24 disjoint action-only development roots found 9/24 depth2-spread vs depth1 action changes and p95/max 328.9/599.0ms; these are the prospective activation evidence only. Do not use those roots for M1382 outcomes.

## Fresh terminal evaluation

For each locked root, draw four independent hidden worlds without replacement from the public unseen multiset. Apply both actions to each same hidden world, continue each branch using the same frozen static-equity rank-one policy and common continuation RNG, then record terminal MP and spread deltas. Save public-root/action hashes, aggregate score differences, W/D/L, and times only; never serialize hidden tile assignments or order.

Fresh engine RNG seeds: 138220000–138220095. Fresh hidden worlds: 138230000–138230383. Bootstrap seed 138240001, 20,000 cluster resamples. No official match seeds or external games.

## Decision rule

Primary: depth2-minus-depth1 match points, first averaged over four worlds within each of 96 root clusters; 95% cluster bootstrap CI. Secondary: W/D/L transitions, mean spread delta, root action changes, root latency and full-call counts, and estimated game-total chooser time at M1372's observed 12.307 SearchAgent decisions/game. Advance only if mean MP gain >=+0.02/root and CI lower bound >0. Otherwise close without tuning. A pass permits only a separately registered serious-opponent comparison and no champion-default change.

No outcome-based root selection, root replacement, exclusions, retuning, or criterion change. M1372 final outcomes are not used to select or weight roots. No hidden rack data enters root action choice.

## Amendment 01 — M1378 continuation helper import failure

M1382 action selection and all 96 actions were locked before outcomes. The first terminal invocation reconstructed the first fresh hidden world, then the frozen M1378 continuation helper raised `NameError` because `native_topk_static_equity` was referenced without being imported. No terminal branch completed and no outcome was recorded. Retire world seed 138230000. Keep the remaining original seeds retired as a precaution; replace the terminal-world block with 138231000–138231383. The M1382 runner now binds the existing native static-equity rank-one function into the helper at runtime; no policy, action, cohort, continuation rule, sample count, or gate changed. Preserve the empty failed-attempt progress file; resumed output is `M1382_terminal_progress_attempt02.jsonl`.

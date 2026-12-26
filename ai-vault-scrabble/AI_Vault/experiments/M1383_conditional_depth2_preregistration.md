# M1383 preregistration — phase-gated depth-2 search

## Question and fixed rule

M1382's prespecified whole-cohort gate failed. Its descriptive stratum deltas were positive for low-bag lead/tie, low-bag trailing, and mid-bag trailing roots, and negative for mid-bag lead/tie roots. M1383 prospectively tests the one fixed policy implied by that development evidence: use depth-2 spread 6x4 iff bag count is 7–14 or the actor trails; otherwise use current depth-1 6x4. The gate is fixed before any M1383 action or terminal outcome. M1382 outcomes are not reused.

Compare this conditional policy with current depth-1 on 192 fresh public source clusters (48 per M1381 stratum), selected deterministically from unused M1372 clusters after excluding the M1381 smoke/pilot/confirmation clusters and exposed cluster 20303149. Selection reads only public view and cluster/turn routing fields. Do not inspect M1372 match results or hidden tile fields.

Both arms use same root, seed, equity top-six support, 4 trials, max-score reply, uniform independent rack sampling, 1,800ms cap, exact-endgame threshold 6 (inactive), and score-sacrifice guard. The candidate equals the depth-1 action in mid-bag lead/tie; other strata use depth-2 spread. Lock and audit all actions before terminal evaluation. Require all 192 roots and candidate legality/top-six support; each arm p95 <=2,000ms and max <=2,050ms.

## Terminal evaluation and gate

For each root, draw four independent hidden worlds without replacement from its public unseen multiset. Apply both fixed actions to the same worlds, continue with the frozen native static-equity rank-one policy and common continuation RNG, and persist public root/action hashes and paired score deltas only. No hidden rack or bag assignment is serialized.

Fresh engine seeds 138330000–138330191; world seeds 138340000–138340767; bootstrap seed 138350001 with 20,000 source-cluster resamples. Primary: conditional-policy minus depth-1 match points/root, averaged over four worlds within root. Advance only if mean >= +0.02 MP/root and 95% cluster-bootstrap lower bound >0. Secondary: W/D/L, spread, action changes by stratum, root latency, and projected chooser work at 12.307 decisions/game. This is a local fixed-continuation screen only; passing permits a separate serious-opponent preregistration, never a default change.

## Amendment-free failure handling

The prior M1378 helper's missing `native_topk_static_equity` binding is repaired in the M1383 runner before any hidden world. A disjoint static-pick smoke must pass before action locking. Any seed drawn during a failed terminal attempt is retired; preserve partial progress and prospectively amend with fresh seeds before resuming. No outcome-based exclusion or threshold retuning.

## Amendment 01 — feasible independent source-cluster quota

The initial outcome-blind cohort preflight found only 109 globally distinct unused M1372 source clusters across the four strata; per-stratum availability counts overlapped because a single game can contribute turns to multiple strata. No actions were searched and no seeds or outcomes were used. Replace 48 roots/stratum (192 total) with 25 roots/stratum (100 total), assigned by deterministic maximum flow so every selected source game appears once. All policies, conditional rule, worlds/root, clock gate, MP threshold, and uncertainty criterion remain unchanged. Engine seed range is 138330000–138330099 and world seeds are 138340000–138340399; bootstrap seed remains 138350001. If 100 unique roots are infeasible, stop before action search.

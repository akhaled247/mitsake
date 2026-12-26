# M1378 preregistration — marginal terminal value of depth-1 rollout

## Question

Does the existing production depth-1 6x4 SearchAgent policy improve actual terminal match points over the same static chooser on public competitive roots, when both act from the same root and hidden worlds are independently sampled after actions are locked?

## Frozen cohort and policies

Use only `public_view_before` records in the already completed M1350 main-control turn file. Select at most one root per source seed (paired seat-swapped games share a seed), from player-0 search decisions with a valid public view. For even source seeds select the earliest record at bag 15–30; for odd source seeds select the earliest at bag 31–60. Iterate source seeds in ascending order. This yields at most 32 independent source-seed clusters, balanced across bag phases. Root selection uses no outcome, score-after, move-after, hidden-rack fingerprint, or post-root data. Preserve the full cohort before running either policy.

At each root, arm A selects static-equity rank one from native top-6 support. Arm B uses the existing Rust SearchAgent with the same equity top-6 support, production depth-1 6x4 (six candidates, four trials), current production evaluator and deterministic root RNG derived from the source seed. Log candidate identities, action, legal status, actual trials and latency. Counterbalance call order by root index. Lock every root action before sampling/reading terminal continuations.

For each root, construct four fresh hidden worlds by sampling an opponent rack and bag without replacement from the public unseen multiset. Seeds are 137880000–137880127, assigned consecutively by root then world; each arm uses the same sampled world. Apply each locked root action, then continue both branches with the same frozen static-equity rank-one policy and common continuation RNG. Outcomes are used only after all root actions are locked. Serialize public root hashes, action hashes, aggregate outcomes, and timing; never serialize sampled hidden tiles/order.

## Measures and decision rule

Primary: paired terminal match-point difference (W=1, D=.5, L=0), first averaged within source seed across its four worlds, then across up to 32 source-seed clusters. Identical root actions contribute zero without outcome lookup. Secondary: paired terminal spread and action-change count. Report 95% source-seed-cluster bootstrap intervals, policy latency, actual depth-1 trials, and estimated game-total chooser time under the frozen continuation.

Cheap falsification: stop before terminal continuation if either arm fails on a smoke root, selected actions are illegal, support differs, the depth-1 route does not execute, fewer than 7/32 roots change action, mean depth-1 latency exceeds 78 ms, or projected game-total chooser time exceeds 1.9 s (M1372's 0.934 s baseline plus 12.3 SearchAgent decisions at the measured rollout latency). If viable, complete the full eligible cohort and four paired worlds/root without replacement or post-result exclusions. Advance only to a separately registered serious-opponent test if all roots/worlds complete without error, at least 7 roots change, mean MP delta is at least +0.02/root, and the 95% source-seed-cluster bootstrap lower bound is above zero. Otherwise close as no demonstrated marginal terminal value. This is an exploratory development screen, not an external strength claim or default-promotion route.

No official benchmark seeds are used. Source roots are historical public observations; all hidden worlds and continuation RNGs are fresh. Do not inspect source-game outcomes during root selection.

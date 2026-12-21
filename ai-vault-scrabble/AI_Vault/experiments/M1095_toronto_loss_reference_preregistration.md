# M1095: M1094 Toronto loss/control reference

Prospective diagnostic frozen after the M1094 integrity pass. No game seeds or M1038 artifacts are used. This analyzes only actor-visible M1094 decision starts and their recorded chosen actions; terminal outcomes are used only to stratify the fixed sample.

## Frozen selection

- From the 40 complete M1094 games, select six losses with the smallest absolute final spread, one game per seed cluster. Select four wins with the smallest positive final spread from clusters not used for losses. Ties sort by seed, then game index.
- In each selected game, select the Mitsake decision with the smallest absolute actor-relative score lead among decisions after at least four prior Mitsake decisions, with at least 12 placed board tiles, bag count 8–55, and absolute lead at most 60. Ties sort by Mitsake decision index, then trace line. If a selected game has no eligible decision, the diagnostic stops without substituting another game.
- Persist selected seed/game/seat, trace SHA-256, line number, action, and public view before evaluating any candidate.

## Paired continuation diagnostic

- Reconstruct each frozen public view and independently verify the recorded Mitsake action against generated legal plays. Never read the full game state, actual opponent rack, or future trace while evaluating a view.
- Evaluate the recorded action and a frozen set of legal alternatives: the champion's six equity roots, the recorded move if absent, then top-scoring moves until eight total. This diagnoses the existing root-support/ranking boundary.
- Use 384 fresh uniformly sampled unseen opponent racks per position, common across all root actions. The first 128 worlds select the candidate preferred by predicted win/draw rate and the candidate preferred by expected spread; the remaining 256 worlds are a held-out paired comparison. The native legacy depth-two diagnostic evaluates each legal root against the same sampled rack and continuation RNG; combine its returned continuation margin with the public actor-relative score lead to classify W/D/L. This continuation is a local one-response/one-counter model, not a calibrated full-game oracle.
- Report held-out paired W/D probability and spread deltas versus the recorded action, uncertainty resampled by seed cluster, candidate admission/ranks, and wall time. A repeatable loss mechanism requires the same intervention to improve held-out W/D probability in at least four of six distinct loss clusters without reducing the four-control aggregate; otherwise no engine change or strength claim.
- Keep defaults unchanged. Only a supported, already-runnable opt-in gets a disjoint local position screen; any external strength claim requires a fresh prospective Toronto panel under the existing clock and integrity rules.

## Limits and outputs

This outcome-stratified development sample is for mechanism discovery, not unbiased regret estimation. The shallow continuation's W/D category is a model-based position estimate, not an observed game result. The required output is a frozen sample manifest, per-position paired results, concise closeout, and an executable local invocation. No seeds are reserved or consumed.

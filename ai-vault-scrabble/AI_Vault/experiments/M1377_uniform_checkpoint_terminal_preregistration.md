# M1377 preregistration — fresh terminal value of the uniform-union checkpoint

## Question

Does keeping the last completed full depth-2 uniform-union round recover terminal match points compared with the current uniform-union policy under the same per-decision clock and public root information?

## Frozen policies

For each fresh game seed, advance a new local game to ply 12 using the frozen static equity-first policy. At that public root, run the existing `equity_score_union` policy and the M1376 opt-in `equity_score_union_checkpoint` policy on the identical `PublicView`, each with 12 root candidates, eight uniform depth-2 trials, rollout cap 1,200 ms, and the same independent search RNG seed. Alternate call order by seed parity. Lock both root actions before reading any terminal result or running continuation branches. Candidate and baseline use only the public root state; no hidden rack/bag information may enter the decision.

If the root actions are identical, record a zero paired difference and discard terminal scores without inspection. Both locked-action branches still run the frozen static equity-first continuation policy with a common continuation RNG stream initialized from the game seed so actual game-total chooser time is measured on every root. If root actions differ, analyze both terminal scores. Hidden tiles are used only by the simulator after choices are locked. Primary outcome is root-actor paired match-point delta (win=1, draw=0.5, loss=0), averaged over all 96 independent seed clusters, with unchanged roots contributing zero. Supporting outcome is terminal spread delta. Measure each arm's complete game-total chooser wall time, root decision p50/p95/max, legal actions, and errors.

## Fresh seeds and analysis

- 96 local development game seeds: 137710000–137710095.
- Independent activation smoke: seed 137719999, excluded from all estimates and gates.
- No M1376/M1375 seeds, official benchmark seeds, or reused game clusters.
- Percentile bootstrap: 20,000 resamples by root seed, seed 137730001.
- Runner records all root decisions and terminal values for changed roots. No hidden rack/order or unrelated user data is serialized.

## Integrity and advance gate

Complete all 96 seeds; retain any failed/incomplete seed in the report and do not replace it. Audit legality of both root actions and continuation completion before analysis. No post-result exclusions or criteria changes.

Advance only to a separately registered serious-opponent test if all 96 roots complete, at least 8 root actions differ, no illegal actions/errors occur, root decision p95 <=2,000 ms and max <=2,050 ms, paired mean MP delta >=+0.05/root, and the 95% seed-cluster bootstrap lower bound is >0. Report actual game-total thinking time and any resource imbalance. A miss rejects or leaves this checkpoint's play value unproven; it does not authorize a default change. No champion promotion is possible from this internal screen.




Before invocation, the continuation rule was clarified: identical-action branches are simulated for game-total timing, but their terminal scores are not read or stored; their paired outcome difference remains exactly zero by identical root action. This supports time accounting and does not alter the registered sample, action, outcome or advance gates.


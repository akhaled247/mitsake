# M1413 preregistration — spatial evidence as one legal root proposal

## Hypothesis

The frozen M1373 actor-win spatial head predicts future occupied squares (M1400) but its direct summed-square action ranker was poor in a three-game smoke (M1401). A length-normalized log ratio of actor-win to unconditional actor-placement probabilities may still nominate one useful alternative from static equity ranks 7–32 while preserving the production action.

## Frozen roots and choices

Use 60 fresh deterministic local self-play games, seeds 141310001–141310060, with the established top-2/top-4/top-8 policy schedule. For the first eligible actor state per game, require a valid immediately prior own post-refill afterstate, bag 20–45, and at least 10 board tiles. Freeze the current 6x4 production action and static equity top-32 list. Evaluate the frozen M1373 spatial model on the exact prior afterstate. From ranks 7–32 only, choose one proposal maximizing the mean over newly covered squares of `log(p_self_win + 1e-6) - log(p_self_square + 1e-6)`, ties by static rank. Candidate and baseline actions are selected using actor-public information only. If fewer than 16 roots produce a legal proposal distinct from the production action, stop before terminal worlds.

## Fixed-action terminal screen

Lock all roots/actions before drawing worlds. For each changed root, sample eight independent physical opponent-rack/bag assignments from the public unseen multiset; share each assignment and deterministic RNG namespace between candidate and baseline branches. Apply the locked root action, then finish with the existing static max-score policy. Verify legality, transition scores, tile conservation and final settlement. Persist only aggregate per-root W/D/L match-point and spread outcomes, action hashes, latency, hashes and seed identifiers; no rack, bag, board or action strings.

## Advance gate

Report candidate activation, mean paired terminal MP/spread deltas, paired root-bootstrap 95% intervals, and actual proposal/production chooser CPU and wall time. Advance only if at least 16 changed roots complete, mean MP delta is positive with a root-cluster 95% lower bound above zero, and all paired replays pass. Passing permits a separate fixed-search-support test under the same native work. It is not a strength claim or production-default authorization.

## Integrity

The M1373 model is frozen and used without refitting. M1400/M1401 cohorts and all prior terminal-world seeds are excluded. Root/action lock hashes are written before any terminal result is read. No hidden information is provided to model or chooser.

# M1287: late-game root omission replication

## Question

Does the single late-game outside-equity-six candidate observed in M1286 recur across additional, cluster-disjoint M1284 control positions? This is a targeted proxy replication for candidate admission; it cannot establish that a wider pool wins more games.

## Cohort and firewall

Use audited `M1284_panel_control_turns.jsonl` public views only. Assign each seed cluster the result of its smallest `game_index`, as in M1286. Exclude all 12 M1286 clusters. Select eight win and eight loss clusters with a search play at bag count 7-19; within each cluster choose the first-game play closest to bag count 13. Resolve within-label selection by the fixed SHA-256 ordering `M1287:<label>:<cluster>`. Run `--preflight` before world evaluation and preserve the exact 16 clusters.

Only the public view, recorded legal action, and post-audit W/L label are used. Never supply hidden opponent racks or realized draws to the decision/value code. M1284 positions and outcomes remain development data only.

## Frozen measurement

For each selected view, compare the six production equity roots with the union of equity-six, immediate-score-six, and the recorded legal action. Score all roots on the same 32 fresh sampled public unseen-rack worlds using the existing D1 legacy and D2 legacy diagnostic APIs. Use fresh namespace 128709041. Report the D2 union-best outside-equity-six rate, its points above the D2 equity-six best, actual chosen-root D2-reference regret, and D1/D2 action-gap correlation. Bootstrap loss-minus-win omission delta by cluster within the one late phase, with 20,000 resamples and seed 128709042.

## Decision and limits

A recurring, material outside-root proxy advantage would justify a late-only candidate-admission prototype on fresh public development positions. It does not justify changing production policy or a champion default. A one-position result or a null result closes this targeted hypothesis. D2 legacy is policy-dependent and is not terminal truth.

## Integrity

Use a separate unselected cluster for smoke. Freeze source, runner, and native binary hashes. Preserve all matrices and an independent audit. No official seed is reserved or consumed; no new match runs or strength claims are allowed by this diagnostic.

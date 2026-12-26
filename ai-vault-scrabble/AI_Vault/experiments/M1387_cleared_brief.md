# Cleared brief: next Mitsake research cycle

Mitsake is an offline CPU Scrabble engine. A frozen, out-of-sample replay study found a simple Macondo reply-choice model predicts the opponent's selected legal move much better than a max-score baseline (held-out log-loss reduction 1.69 nats/action, cluster-bootstrap 95% CI +1.39 to +1.99). This is prediction evidence only; it does not establish playing-strength gain. Earlier depth-2 terminal screens were inconclusive, so extra search is not the presumed answer.

Recommend one high-value, falsifiable next task to determine whether reply-policy accuracy improves Mitsake decisions. Prefer an isolated candidate-policy substitution in the existing search, using independent public roots and matched hidden-world samples, then a bounded terminal-outcome comparison under the same fair clock. Keep the champion as baseline, preserve its exact candidate support/work and all registered adoption gates. First verify activation and test the cheapest falsifier. Do not claim strength from prediction loss or a proxy. If useful, require direct fixed-action terminal win/draw/loss evidence before any fresh-seed opponent match.

Return a concise task, exact measurable advancement criterion, and minimal verification sequence. Do not inspect data or make changes.

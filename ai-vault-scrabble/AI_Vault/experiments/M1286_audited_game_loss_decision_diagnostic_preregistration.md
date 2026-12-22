# M1286: audited-game decision error stratification

## Question

In fresh, audited Macondo games, do actual SearchAgent decisions in losses show greater production-depth1 sampling regret, depth1/depth2 evaluator disagreement, or depth2-reference candidate omission than decisions in wins? The current diagnostic value is a policy-dependent proxy. This is a development association study, not a causal strength test.

## Data firewall and cohort

Use only `M1284_panel_control_turns.jsonl` and its audited control-arm completion records after both M1284 arms passed independent audit. Do not inspect M1284 paired-arm turn outcomes for cohort choice. For each seed cluster, assign the result of the smallest `game_index` to that whole cluster, then deterministically select two win and two loss clusters in each phase (early bag >=45, middle 20-44, late 7-19). Within each selected cluster, select one search play from the first game closest to bag counts 65, 32, or 13 for its assigned phase. Keep exactly 12 distinct clusters. The seed cluster is the bootstrap unit.

Only the public view, legal moves, selected action, and final game W/D/L label are used. Hidden opponent racks and actual draws are not supplied to any value calculation. M1284 outcomes may stratify this exploratory diagnostic; they cannot serve as fresh confirmation or be used to claim engine strength.

## Frozen calculations

For each selected view, form the union of six production equity roots, six immediate-score roots, and the legal action recorded in the game. Use 32 newly sampled common unseen-rack worlds and compute depth1 legacy and depth2 legacy values for every root on each same world. Record actual-root support, D2-best-outside-equity-six, full-32 D1/D2 action-gap correlation, actual chosen-root regret to the D2 union best, D1-best regret to the D2 union best, and union-minus-equity-six omission delta.

For the six production equity roots, emulate 64 independent four-world D1 decisions and record selection regret against the full-32 D1 best. Use the preregistered fixed seed namespace 128609041; no game or match seeds are reserved. Report win-minus-loss differences by phase-balanced cluster bootstrap with 20,000 resamples, seed 128609042. No thresholds, exclusions, or sample counts change after any values are observed.

## Interpretation and limits

If actual-root or D1 regret is higher in losses, that identifies an association worth testing with a distinct evaluator or search change on fresh development positions. It does not show that choosing the D2 proxy-best move would have won the game. A null association does not prove the policy is sound: D2 is a shallow proxy and 12 clusters have low power. Candidate-omission and sampling metrics are reported separately from evaluator/horizon disagreement.

## Integrity

Run an excluded-position smoke from a cluster not selected for the 12-view cohort. Freeze hashes for the audited source, runner, and native binary. Save selected clusters, public root identities, all world matrices, exact sampling schedules, game labels, and an independent recomputation audit. No source/default change, external opponent invocation, or strength claim follows from this diagnostic.

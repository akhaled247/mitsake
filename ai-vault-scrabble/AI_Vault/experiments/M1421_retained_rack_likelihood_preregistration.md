# M1421: predictive test of observed-play likelihood for rack inference

## Rationale and scope

M1420's fresh fair-clock panel passed both blind audits but failed its registered strength gate: candidate-minus-control MP -0.0208 (95% paired-cluster CI [-0.0625,+0.0208]) and mean spread -2.192. No default changed.

M1386's frozen LEVEL5 mixture improved held-out Macondo action log loss by 1.692 nats/action on 768 actions / 48 clusters. M1388 found forward reply substitution costly and terminally neutral. M1421 asks the narrower, distinct question whether the calibrated likelihood of an already-observed action improves posterior prediction of retained opponent tiles. Bayesian Scrabble opponent modeling has shown value when action observations bias hidden-rack samples (Richards & Amir, IJCAI 2007, https://ijcai.org/proceedings/2007/239). Macondo's first-party inference account explains why static action ranking can systematically miss setup plays and why its stronger simulation likelihood is costly (https://cesardelsolar.com/posts/2026-04-26-bayesian-inference-scrabble/). This screen can reject the static likelihood; it cannot establish playing strength.

## Frozen cohort and information boundary

Use local `M1372_main.turns.jsonl` public decision history. There are 231 source clusters. Exclude the M1386 hash-first replay smoke and all 48 M1386 held-out validation clusters. From the remaining clusters, select the following 24 by ascending SHA-256 of `M1421|cluster|M1372|seed`:

`20303241, 20303157, 20303268, 20303262, 20303164, 20303331, 20303319, 20303294, 20303314, 20303362, 20303352, 20303238, 20303298, 20303250, 20303254, 20303356, 20303176, 20303255, 20303342, 20303354, 20303285, 20303170, 20303195, 20303325`.

Reserve the next eligible cluster, `20303367`, for replay/activation smoke and exclude it from scoring.

Within each cluster, select at most 16 Macondo placement actions by ascending SHA-256 of `M1421|decision|M1372|seed|game_index|turn_index`, before evaluating eligibility. Keep only observations with bag count 7–20 immediately before Macondo's action, at least three tiles retained before refill, a preceding SearchAgent placement, and a replay-verified public tile transition. Report the eligibility rate. Do not backfill from unselected actions. Reconstruct the target rack in memory only for scoring; use only public history and proposed racks to calculate likelihoods. Save no rack, tile assignment, board, move, or outcome data.

## Matched posterior comparison

For each eligible observation, use the existing exact draw-conditioned physical proposal and transition, with 128 proposed old racks and independently seeded refill transitions. All three arms receive identical proposals and refill samples:

1. Physical uniform legal-action likelihood, `1 / legal_action_count`.
2. Existing static-equity normalized softmax action likelihood at T=3.
3. Frozen M1386 LEVEL5 likelihood: normalized 0.5/0.3/0.2 over the top three native static-equity legal plays, plus the fixed 2% uniform-over-all-legal-actions floor. Use the exact legal-action count in that floor; an action outside the top three receives only the floor.

The primary metric is the per-observation Brier score for the 27 tile-presence marginals of the opponent's current rack, averaged first within source cluster. Report paired cluster-bootstrap 95% CIs for LEVEL5 Brier reduction versus each baseline using 20,000 resamples and seed 142150001. Secondary metrics are normalized expected tile-count error, posterior ESS, unique current-rack support, fallback rate, eligibility, and inference wall/CPU time by likelihood. Report p50 and p95 latency. No fitting or threshold adjustment on this cohort.

## Stop and advance rules

Stop as insufficient evidence if fewer than 60 eligible observations or fewer than 20 eligible clusters remain after the frozen filter. Advance the predictive hypothesis only if LEVEL5 has lower primary Brier score than both baselines and both paired-cluster 95% CIs for Brier reduction have lower bounds above zero. Treat a p95 likelihood-evaluation time above 100 ms per observation at 128 proposals as infeasible for direct use under the current consumer-CPU game clock; do not integrate it. An accuracy pass with cost failure is still no integration. Any other result closes this route without a strength claim.

An accuracy-and-cost pass permits a separately registered, bounded action-choice/terminal-value test with unchanged root support and forward reply policy. It does not authorize a default change or external strength claim. Existing M1386/M1388 results remain unchanged.

## Provenance and artifacts

The implementation must freeze the source and turn-log hashes before the screen. Save aggregate metrics, selected cluster IDs, hash manifests, replay counts, and integrity witnesses only. Keep all NWL23 data, reconstructed hidden state, and local engine data inside the repository's authorized local environment. M1421 uses no official or match seeds.

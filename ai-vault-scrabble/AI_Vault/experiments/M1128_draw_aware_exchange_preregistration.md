# M1128: draw-aware exchange decision screen

Status: registered before fixture extraction and utility evaluation. This is an archived-data diagnostic, not a game-strength test.

## Question and falsifier

Can an exchange action evaluated with public unseen tiles, replacement draws, the opponent's intervening max-score play, and our next best counter-play beat the play Mitsake actually chose in representative public views? The hypothesis fails to advance if it does not meet every gate below.

## Cohort and information boundary

Use M1126 depth-2 Mitsake `decision_start` / `decision_complete` traces only. Deterministically select 12 legal play views from distinct clusters: four early (bag >=45), four middle (20–44), four late (7–19), earliest eligible actor-seat view by cluster then trace order. Selection may inspect only the public start view, recorded action legality, and trace metadata needed to identify actor/cluster; no game outcomes, opponent rack, scores after the decision, or other actor's hidden information enter selection. Freeze selected view and action hashes before evaluation. Require seven tiles in our rack and bag >=7.

For each view, sample hidden opponent racks uniformly without replacement from the public unseen multiset. After removing that rack, the remaining bag plus returned exchange tiles supplies replacement draws. Use independent deterministic world IDs split into 16 discovery and 32 held-out worlds per view. Both arms share each held-out hidden rack and all downstream draw randomness. World seeds derive from SHA-256 of the preregistration ID, view hash, and world index; no official match seeds are involved.

## Frozen actions and utility

Baseline is the recorded legal play. Exchange candidates are counts 1..7; for each count, choose the subset of our rack maximizing current KLV leave, deterministic lexicographic tie break. Refill to seven from the post-opponent-rack bag after returning exchanged tiles. Exchange scores zero and leaves the board unchanged. Then simulate the opponent's maximum-score legal play, refill that opponent to seven from the same remaining bag, and simulate our maximum-score counter-play. Utility is root score minus opponent reply score plus our counter-play score plus KLV leave after that counter-play. No terminal adjustment or opponent policy learning is included. These simplify both arms identically and limit interpretation to this rollout proxy.

Choose the exchange count with highest mean utility on discovery worlds (ties favor baseline, then fewer exchanged tiles). Compare the resulting fixed action against baseline on held-out worlds with common random numbers. Report paired deltas by view, bag stratum, selected exchange frequency, action-size choices, legality/tile-conservation checks, and wall time.

## Advance gates

Advance to an opt-in implementation only if (1) an exchange is selected in at least 3/12 views; (2) held-out average paired utility delta is at least +2.0 points and its two-level bootstrap 95% percentile interval (resample views, then held-out worlds within view; 10,000 replicates, seed 1128) has lower bound above zero; (3) all three strata are represented among selected exchanges; and (4) no stratum's mean held-out delta is below -2.0. Otherwise close with no engine change. Report compute cost without using it to change the gates. Even a pass is only a proxy-quality signal; fresh preregistered strength comparison and normal correctness/champion gates remain necessary.

## Reproducibility

Input traces are the archived M1126 candidate arm. Preserve fixture selection, frozen hashes, script, raw per-world results, aggregate, and closeout alongside this registration. No seeds are reserved or invoked by this screen. No criterion will be changed after results are observed.

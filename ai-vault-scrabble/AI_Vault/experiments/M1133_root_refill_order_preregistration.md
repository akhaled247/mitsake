# M1133: correct root refill timing in depth-2 rollouts

Status: prospectively registered before source edit and evaluation. Diagnostic only; no match seeds or strength inference.

## Hypothesis and falsifier

The current depth-2 rollout refills our root rack after the simulated opponent reply and refill. Real `Game._play` refills our rack before the opponent begins its turn. Correctly ordering that draw may improve root-action choices because it changes the unseen bag available for the opponent's refill and our counter-rack. The hypothesis does not advance unless every registered decision-quality and cost gate below passes.

## Frozen cohort and candidate set

From M1126 depth-2 Mitsake `decision_start` traces, choose 12 legal play views from 12 distinct clusters: four early (bag >=45), four middle (20–44), four late (7–19), earliest eligible view within cluster/trace order. Use only public view, actor/action legality, and cluster/trace metadata. Do not use game outcomes or hidden racks. Save canonical view/action hashes before evaluation.

At each view, regenerate all legal plays and freeze the six highest static-equity roots using the M1126 local NWL23 lexicon and KLV2. Keep the M1126 reply policy (`max_score`), rollout utility, tie breaks, and 6-root candidate set identical in both modes.

## Paired rollout comparison

For each view, sample 16 discovery opponent racks from public unseen tiles using deterministic SHA-256 world IDs. Both modes and every root share each sampled opponent rack and world ID. The legacy mode preserves current draw ordering. The corrected mode draws our root replacement tiles immediately after applying the root play, before generating the opponent reply; the opponent refill then draws from the remaining bag. Both modes continue to use the same opponent max-score move, opponent refill rule, counter-play, and final KLV leave. No other approximation or policy changes.

Choose each mode's root action by mean utility over its 16 discovery worlds, with ties resolved by the frozen static-equity order. Compare the two selected actions on 32 held-out worlds per view, evaluating both with corrected turn order and common opponent racks. Utility remains root score minus opponent reply score plus our counter score plus final leave. Record root action changes, paired utility deltas, tile conservation, and wall time by view and phase.

## Advance gates

Advance only if (1) corrected timing changes the selected action in at least 3/12 views; (2) mean held-out utility gain is >= +2.0 points and a two-level bootstrap 95% percentile interval (resample views, then held-out worlds within view; 10,000 replicates, seed 1133) has lower bound >0; (3) every phase has a changed action and no phase mean is below -2.0; (4) all worlds conserve the tile inventory; and (5) p90 per-view wall ratio corrected/legacy <=1.10. Any failure means no opt-in integration from this screen. A pass supports only a future opt-in and fresh strength route; it cannot change champion defaults.

## Reproducibility and limits

Persist fixture hashes, local lexicon/KLV2 hashes, runner source, raw per-world utility, and closeout. This is an archived-position proxy with max-score replies, not game outcomes. No official seeds will be reserved or invoked. No gates will be altered after results are seen.

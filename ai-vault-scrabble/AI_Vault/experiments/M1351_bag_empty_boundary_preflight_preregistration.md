# M1351 preregistration — bag-emptying immediate rack-out exposure

## Question and scope

Can a legal action that empties a small remaining bag expose Mitsake to an immediate opponent rack-out loss that a non-emptying alternative avoids? This is an outcome-blind development preflight of the distinct tactical route in `LUNA_ENGINE_IDEAS_06.md`; it is not a strength comparison and cannot promote a default.

Use only public decision views and visible moves from the independently audited M1350 main control and treatment turn telemetry. M1350 seeds 20303052–20303083 are disjoint from M1332/M1336/M1337. The extractor may read only `experiment_id`, `seed`, `game_index`, `turn_index`, `agent_id`, `bag_count_before`, `bag_count_after`, `public_view_before`, and `move_notation`. It must not inspect scores after the move, terminal result, game winner, or any other outcome field. The telemetry is used only for a prevalence and mechanism screen; M1350 outcomes are not part of this analysis.

## Fixed public-state rule

An eligible root is a Mitsake `search` turn with public bag count 1–6 where the visible played move legally empties the bag, does not itself rack out, and at least one legal alternative leaves the bag nonempty. Keep at most one root per M1350 seed cluster, selected by the lowest SHA-256 of its public root identifier, independently of score or result. If no such roots occur in a cluster, it contributes zero.

For each root compare the visible bag-emptying move with the highest-score legal non-emptying move. Draw 128 opponent-rack/bag partitions without replacement within each draw from the public unseen physical-tile multiset, using a deterministic root-derived seed. After applying the bag-emptying move, enumerate legal opponent plays. A sample is an immediate losing rack-out threat if the opponent can legally play their entire rack and WESPA-double settlement would leave the root player behind. A non-emptying move has no immediate rack-out event because tiles remain in the bag. Store no sampled rack letters.

## Screen and decision

Advance only to a separately registered terminal-value screen if at least 10 independent seed clusters have an eligible root, at least five clusters show a sampled immediate losing rack-out opportunity, the mean estimated threat probability across selected roots is at least 5%, and the median static score sacrifice of the safe alternative is at most 10 points. Otherwise close this route as low exposure or weak actionability. These thresholds apply only to this mechanism screen; they are not strength-adoption criteria.

Report total eligible states, selected roots/clusters, bag counts, legal-action availability, actual played action and safe alternative scores, sampled immediate rack-out opportunities, score-swing classification, wall time, and per-cluster counts. Preserve M1350 audit hashes and freeze the loaded native extension and rule/lexicon inputs before scanning. No new match seeds are invoked.

# M1152: board-conditioned bingo tiebreak within near-equal utility roots

Status: prospectively registered before selecting the M1152 cohort or generating worlds. Development proxy only.

## Hypothesis

M1147 found that KLV2 leave value tracks board-conditioned next-turn bingo availability, but its highest-leave root matched the highest-bingo root in only half the views. M1151 places most M1126 losses in early/middle play. Test whether, among roots with nearly tied two-ply utility, choosing the root with higher sampled next-turn bingo availability improves held-out decision utility while preserving rack development.

## Cohort and information boundary

Select 12 legal M1126 depth-2 Mitsake public decision views from 12 distinct clusters: six early (bag>=45), six middle (bag20-44). Select earliest eligible view per phase/cluster in ascending cluster order, then enforce cluster uniqueness. Use only public start view, actor/action legality, bag phase, cluster and trace order. Require a seven-tile rack, bag>=20, six legal KLV-equity roots, and public tile conservation. Freeze view/action/root hashes before utility evaluation. No game outcomes or opponent private racks enter selection.

## Common-world policy screen

Per view, generate 48 deterministic common worlds: 16 discovery and 32 held-out. Each samples an opponent rack uniformly without replacement from public unseen tiles, then a common shuffled residual bag/refill order for all six roots. For every root, apply the play, refill Mitsake, apply the opponent's legal maximum-score play, then compute our best counter-score plus retained KLV leave. Also record whether our refilled rack has any legal seven-tile play on the post-reply board.

Control selects the root with highest mean discovery utility (ties keep static-equity order). Candidate first retains roots whose discovery utility is within **2.0 points** of the control root's mean, then selects the root with highest discovery next-turn bingo availability (ties favor control, then higher utility, then static-equity order). On held-out common worlds, compare both selected roots on utility and bingo availability.

## Advance gates

All gates must pass to justify a later opt-in implementation screen: candidate changes >=3/12 actions; held-out mean utility delta >=+1.0 with hierarchical two-level 95% bootstrap lower bound >0 (resample views then worlds, 10,000 replicates, seed 1152); held-out bingo-availability delta >=+0.05 with the same interval lower bound >0; no early or middle utility mean below -1.0; and p90 per-view candidate/control selection-work ratio <=1.50. Otherwise no source/default change. A pass is only a proxy signal, never a strength claim or champion adoption.

## Integrity

Complete public-view/action/root preflight before sampling. Verify rack sampling, refill inventory, legal reply/counter and tile conservation. Persist per-world results, timing, local NWL23/KLV2 and source hashes. No games, official seeds, external services, or champion changes.

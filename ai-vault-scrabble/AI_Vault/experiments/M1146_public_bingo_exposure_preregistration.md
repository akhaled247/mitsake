# M1146: public-inventory bingo exposure screen

Status: prospectively registered before M1146 world generation and utility evaluation. This is a local decision-quality screen, not a strength panel.

## Question

Can common sampled opponent racks identify an affordable Mitsake root move that reduces the chance of giving the opponent any legal bingo, beyond the move in the replay, on outcome-blind M1126 public views?

## Cohort and information

Use the 12 outcome-blind public views selected by M1144 from distinct M1126 clusters, with four each in early/middle/late bag phases. Freeze their existing public-view/action hashes. For each view, use the six existing KLV-equity roots plus the recorded legal action if absent. No game result or opponent private rack enters selection. Use fresh deterministic worlds derived from this registration and view hash: 32 discovery and 32 held-out. Each world samples an opponent rack uniformly without replacement from the public unseen multiset. No official seeds or matches.

## Treatment

Baseline is the recorded legal Mitsake action. Among candidate roots with immediate score at least baseline score minus five, choose the action with the lowest discovery-world fraction in which the sampled opponent rack has any legal seven-tile play on the resulting board. Ties favor baseline, then higher immediate score, then deterministic root id. Evaluate baseline and the fixed candidate on the same held-out opponent racks. The outcome is binary legal-bingo availability only; this is not opponent move selection, score, equity, or win probability.

## Advance gates

Retain an opt-in implementation hypothesis only if all hold: candidate changes at least 3/12 views; held-out mean bingo-availability delta is at most -0.10; hierarchical two-level bootstrap 95% interval over views then held-out worlds (10,000 replicates, seed 1146) has upper bound below zero; mean immediate-score delta is at least -2 points; and no phase mean score delta is below -5 points. Otherwise no source/default change. A pass supports only a separately registered implementation/evaluation, never strength or champion adoption.

## Integrity

Before sampling, verify legal recorded actions, seven-tile racks, public unseen inventory and 100-tile conservation. Verify every generated opponent bingo uses its sampled rack and legal board. Preserve fixtures, source/lexicon identity, world results, runtime and closeout. Do not revise criteria after results.

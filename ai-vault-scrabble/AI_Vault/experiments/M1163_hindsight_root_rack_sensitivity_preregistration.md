# M1163 preregistration: hindsight opponent-rack root sensitivity

**Route:** retrospective replay diagnostic; hidden racks are used only to measure an information ceiling, never as policy input.

## Question

Earlier public-uniform and behavior-conditioned rack screens rarely changed root choices, while Mitsake loses many bingo points. Quantify whether exact knowledge of the opponent rack actually present at the next Quackle turn changes the preferred root action under a simple score-minus-reply proxy. If exact rack knowledge rarely changes root ranking or has little restricted-set value, more opponent-rack inference is unlikely to fix this signal.

## Cohort and action set

Use every eligible Mitsake **play** decision in all 80 M1126 depth-2 games with bag >=20 followed by a Quackle decision-start. This is outcome-blind inclusion by trace completeness and phase. Reconstruct legal actions from each public view. Candidate set is up to six roots ranked by current KLV2 equity, replacing the sixth with the recorded action if it is absent; when fewer than six legal plays exist, use all available legal plays. Verify the next Quackle rack is a multiset subset of public unseen tiles. For actual Quackle replies that are plays, verify legality on the recorded post-root board; report pass/exchange reply kinds separately.

## Comparison

For each candidate root, compute `root score + KLV2 leave - opponent maximum legal score` on the board after the root play. Compute the maximum-reply term in two ways:

1. **Public belief:** mean over 16 deterministic opponent racks sampled without replacement from the public unseen multiset.
2. **Retrospective rack oracle:** exact rack from the immediately following Quackle decision-start.

Select one root under each estimate and record root-switch rate plus the public-selected root's exact-rack regret versus the oracle-selected candidate. Also record final Mitsake outcome strata descriptively. Root sets and public worlds must be frozen before using the actual Quackle rack in calculations.

## Interpretation and integrity

This restricted-set one-reply score proxy is not win probability, causal value, or a strength comparison. The exact rack is deliberately unavailable to any prospective policy. Report candidate-set coverage, legality, public tile conservation, whether Quackle's actual reply attains its max score, and cluster-bootstrap uncertainty. No engine/default/match/official seed changes. This diagnostic has no adoption gate; use it to accept or reject the premise that opponent-rack inference is a material root lever.

## Preflight amendment (before hidden-rack evaluation)

The first public-only cohort scan stopped because some legal positions have fewer than six legal plays. No cohort or hidden-rack result was written or inspected. The candidate-set rule above is amended to use all available legal plays for those positions; all other inclusion rules and comparisons are unchanged.

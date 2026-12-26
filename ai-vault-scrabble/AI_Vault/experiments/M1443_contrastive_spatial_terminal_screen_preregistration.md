# M1443 preregistration — terminal value of contrastive spatial proposals

## Question

M1442's frozen spatial log-likelihood ratio produced legal alternatives outside static top six on 73.6% of 2,822 fresh roots; 27.2% were within 10 static-equity points of the sixth move. Does that proposal have terminal decision value beyond the lowest unprotected static-six action?

## Frozen comparison

- Reuse the unchanged M1373 model and M1442 contrastive score. Generate 60 fresh M1122-policy local games, seeds 14430001–14430060, using actor-public previous-afterstate features. From each game select at most one root by a fixed hash of seed/turn, before value simulation.
- Eligible roots require a distinct contrastive proposal outside static top six and proposal equity within 10 points of the lowest-equity static-six action that is neither static rank one nor the legal immediate-score maximum. Select 24 independent game roots by the fixed hash. If fewer than 24 exist, stop with a feasibility closeout and do not substitute roots.
- For each root, sample 16 physical worlds from the public unseen tile multiset. Use the same hidden-rack assignment and ordered bag for both root actions. Apply either the contrastive proposal or the displaced static-six move, then continue both games with deterministic public static-equity rank one (pass if no play; deterministic first legal exchange if required) to WESPA-double terminal settlement. The continuation never receives the sampled hidden rack.
- Primary: paired terminal match-point difference, proposal minus displaced move, averaged within root then over 24 independent roots. Secondary: paired signed spread, W/D/L counts, action changes, wall/CPU. Cluster bootstrap over root games, 20,000 draws, RNG seed 14430123. Persist progress and aggregate outcomes without tile identities, boards, racks, or move strings.

## Decision rule

Advance only if mean terminal MP delta is at least +0.03 and its root-cluster bootstrap 95% lower bound is above zero. This is a static-continuation development screen only. A pass permits a separate shadow-search or serious-opponent evaluation; it does not permit production integration, a strength claim, or a default change. A failure closes the contrastive proposal route without retuning the model or threshold.

## Integrity

Freeze script/model/feature code/native extension/lexicon before the smoke. Three disjoint smoke games 14439101–14439103 check reconstruction and terminal replay only. No native rebuild, official match seed, coworker-owned source edit, or outcome-based root selection.

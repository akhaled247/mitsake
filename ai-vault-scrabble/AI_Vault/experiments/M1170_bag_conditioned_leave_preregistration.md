# M1170: bag-conditioned post-refill leave value

Status: registered before fixture extraction and utility evaluation. This is an exploratory archived-position decision screen, not a game-strength test.

## Question and hypothesis

Does choosing among the same six legal root plays by expected KLV2 of the *completed rack after refill*, integrating public unseen-tile uncertainty, improve held-out rack equity over choosing by `move score + KLV2(current leave)`? This tests a distribution-conditioned leave evaluator, not a binary bingo bonus. The hypothesis fails to advance if any gate below fails.

## Cohort and information boundary

Use M1126 control-arm traces for clusters 37–40, both seat-swapped games. From each of the eight game trajectories, freeze the earliest eligible legal Mitsake play view at bag >=45 and the earliest at bag 20–44: 16 views, eight per phase. Selection may use only public decision-start fields, legal recorded action, and trace order. Freeze the public view, recorded action, and six-root set before sampling. Roots are the six highest existing Mitsake score-plus-KLV2 plays, with the recorded legal play included if needed. Do not inspect outcome fields, hidden racks, or following actions during selection.

The four match clusters are the independent resampling units; their two seat-swapped games and views remain nested. For each view, sample 32 discovery and 64 held-out worlds. Each world uniformly partitions the public unseen multiset into a hidden opponent rack and remaining bag, then shuffles the bag. Every root in a view uses the same hidden-rack and bag-order world. Each root draws from the front of that bag until its rack reaches seven. World IDs derive from the registration ID and frozen view hash. No official match seeds are used.

## Frozen comparison

Baseline root: maximize `move score + KLV2(current leave)` over the frozen six roots.

Candidate root: maximize discovery-world mean of `move score + KLV2(leave plus that world's refill)` over the same roots. Ties use baseline root, then original root order. Keep the selected action fixed for held-out evaluation.

On held-out worlds, score both fixed actions using the same realized utility, `move score + KLV2(completed post-refill rack)`, with common worlds. This isolates the root-selection effect and is not a win-rate or counterfactual-game utility. Report root changes, paired deltas per view, phase means, cluster/view/world bootstrap intervals, legality and tile-count checks, and runtime. Use 10,000 hierarchical bootstrap replicates with seed 1170, resampling four clusters, then views within selected clusters, then worlds within views.

## Advance gates

Advance only to a separate implementation/confirmation proposal if all hold: (1) candidate changes at least 4/16 roots, with at least 2 changes in each phase; (2) held-out mean paired utility gain is at least +1.0 point/view and the hierarchical 95% interval lower bound is above zero; (3) neither phase mean is below -1.0; and (4) every sampled transition preserves tile counts and produces a seven-tile rack. Any failure closes this screen with no engine change and no threshold retuning. Because the positions are archived and have appeared in other diagnostics, a pass would be development evidence only and would require a genuinely fresh-position confirmation before strength/adoption work.

## Reproducibility and limits

Preserve the frozen fixtures, runner, raw per-world values, aggregate, and closeout. KLV2 availability is required. This screen excludes opponent board response, match outcomes, and total thinking-time effects. It cannot establish competitive strength or justify champion defaults.

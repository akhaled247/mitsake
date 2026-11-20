# M738 external research transfer: MAP-Elites

**Primary source:** Jean-Baptiste Mouret and Jeff Clune, ?Illuminating Search Spaces by Mapping Elites,? arXiv:1504.04909 v1, submitted 2015-04-20: https://arxiv.org/abs/1504.04909.

## Mechanism and assumptions

MAP-Elites discretizes a user-chosen behavioral descriptor space into cells, retains the highest-quality candidate in each occupied cell, and samples from the archive to continue search. This preserves high-quality candidates with different behaviors instead of keeping only one global winner. Descriptors must be meaningful and measurable; a poorly chosen feature grid can make coverage misleading or dilute search. The algorithm offers no guarantee that a particular domain benefits.

## Original evaluation and transfer

The paper reports experiments in modular neural-network design and simulated/real soft-robot design; it does not evaluate Scrabble positions or adversarial test generation. M738 transfers only the archive principle: public roots are candidates, pilot champion-action regret is quality, and bag band / hidden-world support / branching / board occupancy are descriptors. The root source and all hidden-tile evaluation remain governed by fresh NWL23 public-state rules. The Scrabble utility is exact two-decision observation-consistent regret under a frozen GreedyAgent continuation, not the paper's fitness functions.

## Smallest experiment and falsifier

Maintain a deterministic elite per occupied descriptor cell; choose same-cell random controls before opening exact values; score each root using the exact M675-style observation-consistent solver plus a fixed-first-action extension; compare paired exact regret with the registered cell bootstrap. M738 falsifies practical enrichment if the upper 95% endpoint for elite-minus-control regret is <=0. The independent physical-index verifier and resource caps must pass before that result is interpretable.

## Provenance and licensing

Source version: arXiv v1, DOI 10.48550/arXiv.1504.04909. The paper is cited for method only. No source code, dataset, or figures were copied. The experiment implementation is original and uses existing in-repository Scrabble legal-state/oracle primitives. The paper's reported gains in other domains are not evidence for this transfer.

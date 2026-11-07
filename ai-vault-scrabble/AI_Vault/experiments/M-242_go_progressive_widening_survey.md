# M-242: Go progressive widening transfer

## Survey result

Go MCTS literature describes progressive widening/unpruning as beginning with a restricted set of promising actions and exposing further actions as simulations accumulate. Rémi Coulom's Crazy Stone description grows the retained move set with search effort; Chaslot et al. describe progressive unpruning as a gradual increase in branching factor. Both report strength benefits in Go search.

Mitsake's corrected EX-229 PUCT root gives one trial to each of 12 roots before allocating the remaining root budget by the fixed PUCT score. Its confirm was ambiguous. The next distinct mechanism is to expose the already-ranked root actions progressively: begin with the top four, expose one additional candidate every eight total root trials, and retain the existing PUCT selection formula within the active prefix. Keep the 12-root and 96-visit budget limits. This spends early visits differentiating the strongest ranked choices before widening.

This is not a PUCT constant retune. Root priors, candidate order, score/equity evaluator, opponent samples, and final mean-value selection remain unchanged. Progressive widening changes only when candidates enter the selectable root set. The implementation is original; no Go source is copied.

## Sources and provenance

- Rémi Coulom, [*Efficient Selectivity and Backup Operators in Monte-Carlo Tree Search*](https://www.remi-coulom.fr/Amsterdam2007/icgaj.pdf), especially §4.2. The paper describes progressive widening and reports benefits in Crazy Stone's Go results.
- Guillaume Chaslot, Mark Winands, H. Jaap van den Herik, Jos Uiterwijk, and Bruno Bouzy, [*Progressive Strategies for Monte-Carlo Tree Search*](https://project.dke.maastrichtuniversity.nl/games/files/articles/pMCTS.pdf). It introduces progressive unpruning as a gradual increase in branching factor.

No source implementation or data is copied. The 4-root start and one-per-eight-trials schedule are experiment-specific design choices, preregistered in EX-233.

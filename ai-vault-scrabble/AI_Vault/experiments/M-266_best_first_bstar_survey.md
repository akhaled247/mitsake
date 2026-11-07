# M-266 — Best-first proof search for bounded one-bag PEG

Date: 2026-11-01  
Outcome: select one B*-style anytime PEG allocation package for EX-251.

## Evidence from this ladder

The current failure pattern is not a shortage of PEG variants. The experiment repeatedly spends a large fraction of the six-second decision cap without completing the selected finalist work:

- EX-247 completed five physical worlds in its finalist searches, all four activations fell back, and no finalist completed its eight worlds.
- EX-248 completed 20 worlds across two activations, but both activations fell back without full finalist coverage.
- EX-249 completed zero physical worlds and fell back once; aspiration never activated.
- EX-250 recorded eight finalists, zero completed physical worlds, and two fallbacks despite 17,638 PVS scouts.

These outcomes point to the all-or-nothing finalist completion rule and fixed depth-first continuation allocation as an unresolved bottleneck. Another alpha-beta move-ordering knob would leave that structure intact.

## Mechanism survey

Sheppard’s Scrabble endgame paper describes search alternatives including Maven’s B* implementation and reports near-perfect endgame performance. It identifies Scrabble endgames as shallow but very broad. Berliner’s B* algorithm gives each node optimistic and pessimistic values and expands best-first to prove which root arc is best; the search should stop naturally when the bounds separate. It does not rely on an arbitrary fixed depth for every branch. See [Sheppard, “Endgame Play in Scrabble”](https://journals.sagepub.com/doi/10.3233/ICG-2003-26302) and [Berliner, “The B* Tree Search Algorithm” (1979)](https://aitopics.org/download/classics%3ACA55BFAA).

The candidate transfer is an anytime allocation policy inside bounded one-bag PEG: represent each finalist’s unfinished sampled-world work as an interval over the unprocessed worlds, update its bounds when a physical world completes, and expand the finalist/world branch with the greatest ability to change the current best-root proof. Retain the existing full-depth solver for each selected physical world. At the clock boundary, use a refined value only if a preregistered confidence/proof criterion is met; otherwise return the existing stage-zero move atomically. Partial work must never be silently treated as a completed exact PEG value.

This is not a repeat of EX-207 sequential halving or EX-228/229 PUCT root trial allocation: it schedules PEG proof work over finalists and concrete hidden-rack worlds and uses incumbent bounds to decide which proof is still uncertain. It is not an EX-246/247/248/249/250 depth-first PEG parameter change. It does not copy Maven, Macondo, Quackle, or GPL code.

## Risks and guardrails

B*’s original root-best guarantee assumes valid lower/upper bounds. A sampled distribution over hidden racks does not by itself yield exact bounds on the expected move value. EX-251 must label sample-based intervals as confidence intervals, keep untouched-world utility ranges conservative, and never report a probabilistic interval as a proof. The primary intervention is the best-first PEG work scheduler; stage-zero candidate generation, scoring objective, rack model, endgame threshold, EX-182 court, and six-second decision cap stay frozen. The correctness fixture must compare B* output against exhaustive PEG when the entire finite fixture world set is completed and must verify that timeout/low-coverage cases return the unchanged stage-zero choice.

## Source provenance

- Scrabble domain and Maven B*: Brian Sheppard, *Endgame Play in Scrabble*, ICGA Journal 26(3), 2003, [publisher page](https://journals.sagepub.com/doi/10.3233/ICG-2003-26302).
- General algorithm: Hans Berliner, *The B* Tree Search Algorithm: A Best-First Proof Procedure*, Artificial Intelligence 12(1), 1979, [archived paper](https://aitopics.org/download/classics%3ACA55BFAA).
- Only mechanism ideas are adapted. No source code or external data tables are copied.

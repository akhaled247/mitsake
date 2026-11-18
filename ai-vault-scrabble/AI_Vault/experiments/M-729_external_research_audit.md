# M729 external research audit and transfer notes

**Reviewed:** 2026-11-17. This audit does not alter M729's frozen reproduction, arms, metrics, or gates. No external code was copied.

## Scrabble engine mechanisms

### Macondo

- **Source/version:** [How does Macondo work?](https://domino14.github.io/macondo/howitworks.html), project documentation viewed 2026-11-17; implementation version is not fixed by the live documentation page. M729 pins Macondo v0.13.9 separately.
- **Mechanism:** Macondo describes full-width alpha-beta endgame search with transposition tables and aspiration windows. For one tile in the bag it enumerates plays and solves each resulting endgame; its default pre-endgame search is bounded to three plies and uses greedy completion at the horizon. Its documentation says GADDAG move generation may have substantial remaining speed headroom.
- **Assumptions/cost:** Exact endgame is practical only when the branching and unseen-tile count are small; pre-endgame complexity rises quickly with bag size. A faster move generator matters only if profiling confirms move generation dominates the target workloads.
- **Original setting:** Macondo's Scrabble engine, not an independent comparative benchmark.
- **Smallest experiment:** On frozen legal positions stratified by bag size, profile Rust move generation, state application, and evaluation separately; then compare any structural movegen prototype against exact legal-set parity and equal-work throughput. For strategic work, inspect the existing exact endgame and pre-endgame path before adding another search wrapper.
- **Falsifiable prediction:** A new representation materially raises legal move throughput on the strata dominating measured decision cost with exact legal-set parity. If movegen is not the bottleneck or speedup vanishes end-to-end, reject the transfer.
- **Provenance:** Documentation only; no code reuse or license assumption.

### Quackle

- **Source/version:** Katz-Brown and O'Laughlin, [How Quackle Plays Scrabble](https://people.csail.mit.edu/jasonkb/quackle/doc/how_quackle_plays_scrabble.html), live documentation viewed 2026-11-17; no commit/version is specified on the page.
- **Mechanism:** The documented architecture uses fast GADDAG generation, score-plus-leave static ranking, then short stochastic sequences (candidate play, statically ranked opponent reply, refill and own reply), with final values adjusted by a score-and-tiles-left win-probability table. The page reports about 300 iterations/candidate in its described setup.
- **Assumptions/cost:** Opponent reply quality is approximated by the static evaluator. The published page is a mechanism description, not current Macondo-vs-Mitsake evidence; its iteration count is machine/version dependent.
- **Smallest experiment:** M729 is testing the narrower causal question of whether a frozen profile-conditioned stochastic opponent reply changes competitive spread under matched root support and runtime. Do not use Quackle's reported iteration count as a target or infer modern engine strength from the documentation.
- **Falsifiable prediction:** If calibrated stochastic replies matter beyond deterministic max-score replies, M729 should show the preregistered paired spread signal on fresh HASTY and SIMMING blocks; action-model fit alone is insufficient.
- **Provenance:** Documentation only; no Quackle source was copied.

## Imperfect-information search

### Information Set Monte Carlo Tree Search

- **Source/version:** Cowling, Powley, and Whitehouse, [Information Set Monte Carlo Tree Search](https://eprints.whiterose.ac.uk/id/eprint/75048/1/CowlingPowleyWhitehouse2012.pdf), IEEE TCIAIG 4(2), 2012, DOI `10.1109/TCIAIG.2012.2200894`.
- **Mechanism:** Share action statistics in trees whose nodes represent information sets, rather than spending independent search effort in each determinization. The paper identifies duplicated work and strategy fusion as determinization weaknesses and presents multiple ISMCTS forms for different observability patterns.
- **Assumptions/cost:** Sharing helps only when states in an information set have reusable action structure and legal-action availability is represented correctly. The paper itself notes that imperfect-information MCTS is not a general Nash solver; outcomes are domain-dependent.
- **Original setting:** Phantom Tic-Tac-Toe, Lord of the Rings: The Confrontation, and Dou Di Zhu; no Scrabble result.
- **Smallest experiment:** Before another game-level public-information tree (which would repeat M688), build a tiny Scrabble counterexample with exact hidden-rack worlds and show whether shared information-state statistics avoid a measured strategy-fusion error. Then test a separate new mechanism on held-out positions only if the counterexample and runtime gate pass.
- **Falsifiable prediction:** At equal node expansions, shared information-state statistics reduce exact root action regret on positions with repeated public decision structure; if action availability or rack-conditioned branches erase that gain, reject it.
- **Provenance:** Algorithmic ideas only; no source code copied.

### Selection rules inside imperfect-information trees

- **Source/version:** Viliam Lisý, [Alternative Selection Functions for Information Set Monte Carlo Tree Search](https://ojs.cvut.cz/ojs/index.php/ap/article/view/2230/0), Acta Polytechnica 54(5), 2014, DOI `10.14311/AP.2014.54.0333`.
- **Mechanism:** The study compares UCT, Exp3, and regret matching for selection in imperfect-information tree search. In Phantom Tic-Tac-Toe and Goofspiel it reports that UCT's strategy quality can worsen after early convergence, while Exp3 and regret matching avoid that pattern and did better in head-to-head evaluation.
- **Assumptions/cost:** Those findings concern small benchmark games and equilibrium-oriented strategy quality. Mitsake's current objective is score against fixed Macondo profiles, where equilibrium convergence could reduce useful exploitation; the result is not evidence that RM/Exp3 improves Scrabble play.
- **Smallest experiment:** A synthetic matrix study using Mitsake's frozen reply-policy payoff matrices can compare UCT-like, Exp3, and regret-matching root allocation under a fixed compute count, measuring simple regret against exact matrix values and performance against the fixed target policy. Only proceed if it differs materially from archived M673 minimax regret and M690/M682 best-arm allocation.
- **Falsifiable prediction:** A regret-based selection rule reduces held-out fixed-policy root regret at equal simulator calls without worsening volatile/high-bag strata; if it only improves equilibrium exploitability or repeats existing selectors, stop.
- **Provenance:** Published mechanism summary; no implementation copied.

## Selection implication

The sources support keeping M729's opponent-policy claim separate from search strength and compute. For the next research slate, preserve at least three distinct families. A search-family candidate must be audited against M673, M682/M690, M683/M688, and the current diversity policy before implementation; the paper analogies alone do not justify a repeat. The Macondo move-generation claim is a systems lead only after end-to-end profiling. No result here changes the current champion, defaults, or promotion thresholds.

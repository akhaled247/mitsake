# M622 external search audit: MTD(f)

**Primary family:** Search structure and endgame solving. **Status:** source review before preregistration; no implementation copied.

## Primary sources and mechanism

- Plaat, Schaeffer, Pijls, and de Bruin, [“Best-First Fixed-Depth Game-Tree Search in Practice,” IJCAI 1995](https://ijcai.org/proceedings/1995/36), pp. 273–280. The paper formulates memory-enhanced null-window alpha-beta tests and drivers that repeatedly call them to converge on the minimax value. It reports MTD(f) experiments in tournament checkers, Othello, and chess, with iterative deepening and transposition storage; those results do not establish a gain in Scrabble.
- Plaat, [“MTD(f), a new chess algorithm”](https://people.csail.mit.edu/plaat/mtdf.html), algorithm and implementation notes. The driver maintains lower and upper bounds, makes integer null-window searches around a value guess, and relies on a transposition table to retain/reuse bounds. This is a useful explanation, not independent empirical evidence.
- Plaat et al., [“MTD(f), A Minimax Algorithm Faster Than NegaScout”](https://arxiv.org/abs/1404.1511), later exposition of the method and its assumptions.

## Transfer assessment

Mitsake's bag-empty exact endgame is deterministic, alternating, zero-sum minimax with integer terminal score difference. The native solver already classifies transposition entries as exact/lower/upper bounds, and its bounded alpha-beta call currently uses one full-window root pass. MTD(f)'s repeated null-window root driver is therefore a compatible structural experiment. The proposed transfer keeps the same legal move generation, utility, recursive search, and transposition semantics; only the root value-convergence procedure changes. A final action must be recovered with a root-child bound check after value convergence.

The main assumptions to verify are integer-valued utility, a stable state key across repeated searches, correct preservation/tightening of TT bounds, and action recovery for either root-turn polarity. MTD(f) can add re-search overhead when the value guess is poor or transposition reuse is weak; Scrabble's high branching factor and shallow near-endgame trees may differ sharply from the published domains. Runtime and exact root completion, not theoretical node counts, are the relevant outcomes.

## Smallest falsifiable experiment

1. Independently exhaustive small Rust fixtures compare exact value and legal optimal root action for baseline alpha-beta and MTD(f), including both root-turn polarities and a forced terminal move.
2. On only four already-open, M621 development states whose M621 unpruned oracle hit 30,000 calls (m621-dev-002, -005, -007, -008), compare mode-0 bounded alpha-beta with MTD(f), two repetitions/arm/state, 6 seconds per call, alternating order. Do not inspect or search M621 held-out action/oracle outcomes.
3. MTD(f) useful-throughput prediction: at least two additional completed exact root calls out of eight versus baseline. Completed paired values must agree; all returned actions must be legal and independently validated by the same state's completed exact counterpart where available. Node count and elapsed time are descriptive; no strength inference.

## Provenance and licensing

Only algorithmic ideas and bibliographic facts are recorded. No source code is copied. Any later code must be independently implemented in the repository's existing Rust solver and governed by its project license. Source URLs and titles are recorded above; source versions are the cited published paper and author-maintained algorithm page accessed 2026-11-14.

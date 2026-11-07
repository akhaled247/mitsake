# M-267 survey: share exact transpositions across one-bag PEG worlds

**Question.** EX-251's B* treatment used its 6,000 ms decision budget but completed no physical PEG worlds. Can the endgame search reuse exact transpositions across final-draw worlds and root finalists, so repeated positions do not consume the same search work again?

## Evidence and diagnosis

EX-251 recorded two finalist expansions, 24 bound updates, zero physical worlds, zero proof terminations, and two fallbacks. The current PEG evaluator creates a fresh `HashMap` inside the loop for every final-draw world in `evaluate_peg1_candidate_iterative_tt`; the table is discarded before the next world or finalist. The bounded PEG table already stores depth and alpha-beta bound kind, and clears itself at 32,768 entries. It can potentially be moved to the enclosing decision scope without changing the search value, provided its identity key fully describes the evaluated state.

The native state key contains lexicon generation, root player, board, sorted racks, turn, scores, consecutive zero count, terminal state, and endgame mode. It currently omits the bag. PEG consumes the one remaining tile before invoking bounded endgame search, but EX-252 must encode bag contents in the key as a correctness guard before tables are shared. No value from a partial depth or an incomplete physical world may be marked exact; keep the current depth and bound checks.

## External mechanism

Macondo's pre-endgame and endgame documentation describes transposition tables as a core speed mechanism. Its public pre-endgame package exposes `SetTTable` for a table shared across pre-endgame and endgame solves. This directly motivates scoped table reuse across the related final-draw subproblems in Mitsake. The Macondo repository is GPL; only the mechanism is adapted, with no source or tables copied. [Macondo “How it works”](https://domino14.github.io/macondo/howitworks.html), [Macondo preendgame package API](https://pkg.go.dev/github.com/domino14/macondo/preendgame).

Zobrist's paper describes hashing game states for game-playing lookup. An IJCAI comparison of alpha-beta implementations discusses transposition-table use and its interaction with search. These sources support state-keyed reuse while preserving bound semantics; they do not establish a Scrabble strength gain. [Zobrist, “A New Hashing Method with Application for Game Playing”](https://journals.sagepub.com/doi/10.3233/ICG-1990-13203), [“Relative Efficiency of Alpha-Beta Implementations”](https://ijcai.org/proceedings/1983/184).

## EX-252 package

One primary intervention: create a decision-scoped, bag-aware PEG transposition table and pass it through all exact final-draw worlds and finalist searches in one root decision. Retain the existing depth-aware entries, exact/lower/upper bound semantics, and 32,768-entry memory cap. Instrument cross-world probes, hits, and cutoffs. Keep all other optional flags off. The key must prevent any reuse across lexicons, bag states, rack states, turns, scores, or endgame modes. Differential fixtures must show identical values to isolated tables on small exhaustive PEG worlds and no key alias when bag contents differ.

Registered fresh blocks `20264851–20264885` are listed in `docs/plan/benchmark-seeds.md`. Preregister the screen, activation gate, timeout fallback, and conditional exploration-confirm decision before coding. EX-251's seeds cannot be reused. This survey ends with implementation and a panel; the memo is not the iteration's endpoint.

# Architecture comparison — 2026-10-13 session 17

Extends `OPEN_SOURCE_ENGINE_REVIEW_2026-10-13.md`. That note remains the Quackle and Macondo source pass (Quackle `35e11bb21a3b`, Macondo `14c080b57608`). This note adds the BestBot article and the transfer decision after EX-014. No competitor source was copied. No lexicon, leave table, or weight file was downloaded.

## Sources opened this session

| Source | What was retrieved | Date on the page |
| --- | --- | --- |
| [BestBot: It's here!!](https://blog.woogles.io/posts/2025-03-10-bestbot-its-here/) | Full post. Author line: RobbinSteif. | Monday, Mar 10, 2025. Updated the same day. |
| [Macondo homepage](https://domino14.github.io/macondo/) | Feature list and install notes. | No publication date on the fetched page. |
| [Quackle README](https://raw.githubusercontent.com/quackle/quackle/master/README.md) | Build layout, `LICENSE`, `makegaddag`, `data/` for lexicons and strategy files. CI text names Qt 5.15, 6.2, and 6.12. | No algorithm section. |

The BestBot post is an announcement, not an implementation note. Where it is silent, the cell below is **unknown**.

## Twelve questions

| Question | Quackle | Macondo | BestBot |
| --- | --- | --- | --- |
| Move generation and lexicon | GADDAG builder exists (`makegaddag`). Generator details stay in the 2026-10-13 review. Lexica are separate from the GPL program. | User-supplied `.kwg` files. Homepage: default lexicon NWL23; `DEFAULT_LEXICON=CSW24` selects Collins. Graphs are not in the git tree (prior review). | Unknown. |
| Leave evaluation | Strategy files live under `data/`. Whether they are learned was not in the README. Prior review: leave files were not opened. | Homepage: static evaluation, exhaustive leave values, "slightly better than Quackle's." Same page: "it does no machine learning." That "slightly better" is their claim, not our measurement. | The post says it cares about score and leave and about more than total equity. Learned versus hand-tuned: **unknown**. |
| Search depth | Prior review: endgame uses a static playout after the first move, not minimax. Midgame simulator was not read this session. | Homepage: multi-core Monte Carlo. Depth of each sim is not stated on that page. | Post: "a simulation to look at least five moves ahead." No branching factor, trial count, or opponent model. |
| Hidden racks | Unknown from the README. | Homepage links an "infer" command in a video. The inference algorithm was not read. | Unknown. |
| Candidate pruning | Prior review: kibitz length default 10 in `generator.h`. Not re-read this session. | Not stated on the homepage. | Unknown. |
| Win probability | Not in the README. | Not on the homepage. The missing-features list says Quackle's pre-endgame heuristic values did not help in their experiments. | "More than total equity" is not a win-probability formula. Unknown. |
| Pre-endgame and endgame | Prior review: `Endgame::solve` static playout. No TT in `endgame.cpp`. | Homepage: exhaustive minimax, alpha-beta, iterative deepening, multithreading. Fully exhaustive 1-in-the-bag pre-endgame. 2-in-the-bag is listed as missing; Quackle's 2-in-the-bag is described as not fully exhaustive. | Post: "looks at every option" in the endgame, then "almost every option" and "it has its limits." Algorithm unknown. |
| Transposition bounds | No TT in the endgame file already reviewed. | Prior review: `TTExact` / `TTLower` / `TTUpper` in `transposition_table.go`. Not re-opened this session. | Unknown. |
| Parallelism and cost | Not in the README. | Homepage: multi-core sim; endgame multithreading; "about 70 games per second" self-play on a 2017 iMac. Their hardware claim. | Post: slow enough that a human can think on the bot's clock. No seconds-per-move figure. |
| Training data | Not stated. | Homepage: no machine learning. | "AI-driven" is not a dataset. Training data, loss, and reproducibility: **unknown**. |
| Code license | README points at `LICENSE`. Prior review read GPL-3.0-or-later for the program, Revised BSD through 0.92. | Prior review: GPL-3.0. Homepage does not restate the license. | No source offered in the post. Nothing to reuse. |
| Lexicon license | `data/lexica/copyrights.txt` in the prior review. Do not vendor Collins or NASPA. | KWG files are user-supplied. CSW24 is named as an option, not included. | Unknown. |

## Classification against this engine

| Technique | Status here | Transfer decision |
| --- | --- | --- |
| Anchor trie, not a GADDAG | Implemented (D-003) | Do not rewrite it to resemble Quackle. |
| Placeholder leave table | Implemented, frozen (D-007) | Do not copy Macondo or Quackle strategy files. GPL plus an unmeasured "slightly better" claim. A new leave model needs its own data split and preregistration. Not this cycle. |
| One opponent reply, max score | Implemented | BestBot's "at least five moves" is the public contrast. See the next-cycle choice below. |
| Uniform unseen-tile sample | Implemented | Rack inference stays unknown for BestBot and unread for Macondo's infer command. |
| Top 6 by equity, 4 trials | Implemented | No change from this review. |
| Exact endgame, bag empty, ≤6 tiles, pass included, no bound flags | Implemented (D-015) | Do not add Macondo bound flags without a failing root. Do not replace the solver with Quackle's static playout. |
| 1-in-the-bag pre-endgame | Absent | Macondo publishes this as a feature. Frequency in our matches is unmeasured. Do not raise `EXACT_ENDGAME_TILE_THRESHOLD` to get it. A later hypothesis has to define the information set first. |
| Win probability | Absent | BestBot's post does not specify one. Do not invent it. |
| Multi-core search | Absent | Macondo states it. Our match is already about 4.4 s/game on the native max-score path (EX-014). Parallelism waits on a profile that says one core is the limit. |

## Next cycle (one intervention)

**Chosen: deeper simulation (candidate H1), not yet preregistered.**

Why this one: EX-013 changed every trial's formula and moved 3 of 40 games. EX-014 changed the terminal branch, fired on 4 of 40 games, and moved 1 game by +4 spread. Search still trails heuristic by about 31 points (17–23). The measured gap is not the going-out scalar. The BestBot post's only concrete search claim is a simulation of at least five moves. That is a claim about their bot, not evidence our bot would gain the same amount.

Not chosen now:

- Leave refit (H2). Needs a legal corpus and a locked test set. D-007 still blocks tuning on the HY-001 games. Macondo's files are not a free drop-in.
- Pre-endgame (H3). Real in Macondo. Our EX-014 window (empty bag, more than 6 tiles) was rare. Measure how often 1 tile remains before writing a solver.
- Bound flags (H4). D-015. No new failing root.
- Challenge and clock (H5). Still blocked on the WESPA penalty choice.
- Another cache (H6). Protocol forbids it before a profile.

Before any HY-016 code: profile one decision on an opening, a crowded midgame, and an empty-bag position above 6 tiles, in Python and with `SCRABBLE_NATIVE=1`. Record time in root generation, sampling, reply generation, and `solve_exact`. Preregister the depth, the rollout policy, the seed pairing, the runtime cap, and the adoption bar before a match. Hidden racks stay hidden. Do not disable exact endgame in that experiment.

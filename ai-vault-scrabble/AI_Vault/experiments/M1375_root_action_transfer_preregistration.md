# M1375 — memo-seeded game branch copy for WDL root transfer

Registered after M1374's frozen pilot stopped before any terminal outcomes. M1374 measured a high action-change rate but catastrophic latency. M1375 changes only how candidate afterstates are constructed: `deepcopy(game, {id(game.lexicon): game.lexicon})`, retaining deepcopy semantics and alias preservation for all mutable game state while treating the shared lexicon as immutable. The outcome model, features, candidate pool, worlds, policy, and decision rule remain frozen from M1374.

## Question and hypothesis

Does excluding the shared lexicon from recursive copying make the frozen WDL transfer decision feasible under the registered 2,000 ms decision cap, while matching ordinary `deepcopy` state and branch behavior? Hypothesis: copying the lexicon/trie dominates M1374's 55.1 s median / 124.0 s p95. Strong alternative: Torch/model feature construction dominates, so the selective memo changes little.

## Implementation / safety contract

Memoize only the lexicon object by identity; do not hand-copy Game fields. `copy.deepcopy` remains responsible for RNG, board, tile lists, scores, counters, history, and terminal fields. First verify clone parity and isolation against normal deepcopy across representative seeded game states, legal action sequences, RNG draws, and terminal-adjacent states. No root branch may mutate the source or sibling. Shared lexicon is permitted only because its trie/data are immutable in this runtime path.

## Fresh seed blocks

- Activation smoke: 137519998 (fresh formal smoke; an earlier unregistered implementation check used 137519999 and is not part of a gate).
- Outcome-blind pilot: 137510000–137510023 (one first eligible root per game).
- Paired terminal confirmation, only after all frozen pilot gates pass: 137520000–137520095.
- Bootstrap seed if confirmation runs: 137530001.

These are local development seeds, disjoint from M1374 and other M1375 blocks; no official benchmark seeds are used.

## Frozen pilot gates

24/24 eligible roots requested; at least 2 choices changed; all actions legal; candidate-decision p95 <= 2,000 ms and max <= 2,050 ms. Run parity/isolation before smoke. A miss stops before terminal continuations. This pilot is outcome blind; no game result is read.

## Confirmation gates and analysis

If pilot passes, use 96 roots and the exact M1374 paired-continuation analysis and criteria: >=80 eligible, >=5% changed, all legal, p95 <=2,000ms, max <=2,050ms, paired MP delta >=+0.05/root and 95% root-cluster bootstrap lower bound >0. No criteria changes after results. A pass only permits separately registered external strength evaluation; it does not promote a default.

## Model comparison record

Artificial Analysis Intelligence Index v5.1.1, checked 2026-12-24: DeepSeek V4.1 Flash 1214 Max 40 / High 37; GPT-6 Luna Max 24 / xhigh 21 / high 19 / medium 16 / non-reasoning 9 / low 9. Exact free-alias release mapping remains uncertain; same configured model pair as last cycle, so preserve verified assignment OpenCode manager / Luna implementer. Source: https://artificialanalysis.ai/models/comparisons/deepseek-v4-1-flash-vs-gpt-6-luna. OpenCode manager proposal supports memo-seeded deepcopy plus parity, isolation and latency falsification.


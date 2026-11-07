# M-287 survey - cooperative deadlines in Scrabble move generation

**Date:** 2026-11-04. **Purpose:** route the next EX after EX-267's deadline audit.

## Finding

EX-267 made the depth-2 budget include its Rust entry time, but it could not interrupt GADDAG generation once a move-generation traversal had started. The live panels averaged 7,599.6ms (treatment) and 6,877.0ms (control) of measured search per decision under a configured 6,000ms cap. In the matched replays, the deadline was exceeded by more than 100ms in 42/57 treatment decisions and 38/63 control decisions; observed overruns reached 8,658ms and 9,096ms. The current cap checks happen around whole move-generation calls, so one long traversal can overrun before control returns.

## External mechanisms

- Appel and Jacobson's Scrabble move-generation algorithm incrementally traverses a lexicon automaton while exploring board anchors and rack letters. Its paper describes the generator as a backtracking search and emphasizes that large branching can make move generation itself substantial. The transferable idea here is to make the traversal interruptible at bounded recursion checkpoints and retain legal moves found before the deadline. [The World's Fastest Scrabble Program, Communications of the ACM 31(5), 1988](https://www.cs.cmu.edu/afs/cs/academic/class/15451-s06/www/lectures/scrabble.pdf).
- Gordon's GADDAG algorithm also traverses rack/board letter paths and explicitly observes the effect of blanks on traversal cost. This supports checking the clock inside the path walk, not only before/after the call. [A Faster Scrabble Move Generation Algorithm, Software: Practice and Experience 24(2), 1994](https://ericsink.com/downloads/faster-scrabble-gordon.pdf).

## Proposed transfer and limits

Implement a cooperative absolute deadline for depth-2 root and reply move generation. The traversal should stop descending once the deadline is reached and return the best legal partial result accumulated so far; a timed-out reply search must mark the rollout incomplete and fall back under the existing legacy rule. Checkpoints must be amortized so clock reads do not dominate ordinary move generation. Preserve the unbounded public movegen APIs and prove their outputs remain identical when the deadline option is absent.

This is a time-control/correctness mechanism rather than a new evaluator. The expected benefit is that usable search returns within the registered compute envelope, preserving legal moves and completed trial evidence before fallback. It may reduce move quality when a traversal is interrupted. A deadline miss remains a hard stop for strength-panel continuation. No code or copied data tables are taken from these papers.

## EX-268 hypothesis

On fresh seeds, cooperative deadline checkpoints inside native root and reply move generation will keep total Mitsake decisions within 100ms of the 6,000ms target for at least 99% of measured decisions, while returning legal moves and preserving tile conservation. Against the unchanged non-cooperative control at the same configured budget, the treatment's five-game screen must not be crushed; strength evidence remains exploratory and cannot clear a rung. A confirm is eligible only after both arms pass correctness/deadline gates and fit within the policy's combined four-hour cap.

# Hypotheses

Status labels: `preregistered`, `inconclusive`, `supported`, `refuted`, `superseded`.

The timing probe on 2026-10-10 (one greedy-vs-heuristic game, seed 2, 2.42 s, 23 turns, scores 404–432) fixed the sample size. It is not part of HY-001 or HY-002.

## HY-001 — Placeholder leave and exposure vs maximum score

- Status: **inconclusive** (run 2026-10-10, EX-001).
- Claim: `HeuristicAgent` has a score-rate above 0.5 against `GreedyAgent`.
- Result: 16 wins, 1 draw, 13 losses in 30 games. Score-rate 0.55, interval 0.372 to 0.728. Mean spread −3.67 (SE 18.6).
- The interval contains 0.5, which was the inconclusive condition. The spread point estimate favors greedy.
- Do not edit `TILE_LEAVE` or `OPEN_TW_PENALTY` to fit these 30 games.
- Lexicon: ENABLE, 168,551 words. Not CSW24. Endgame: `wespa_double`. Seed 20261010, alternate start.

## HY-002 — Maximum score vs play-biased random

- Status: **supported** on this opponent and lexicon (EX-002).
- Result: greedy won 20/20. Mean spread +403 (SE 20.6). Wilson interval for a 20/20 sweep is about 0.84 to 1.00. The preregistered normal interval was degenerate (0 to 0 around 1) because the sample variance was zero.
- This supports "score maximization beats uniform legal plays." It does not support tournament strength.

## HY-003 — Move-choice rack inference

- Status: open. Not implemented.
- Claim: reweighting unseen-rack samples by how well a fixed opponent policy explains the observed move raises score-rate over tile-count-only sampling at the same rollout budget.
- Blocked on search speed. The probe managed about 10 opponent replies per second.

## HY-004 — Exact endgame threshold

- Status: open. Not implemented.
- Claim: below some unseen-tile count, minimax on the unseen multiset gains more points per game than the one-ply heuristic, at a time cost we can name.
- The solver must not receive the opponent's rack as a known fact.

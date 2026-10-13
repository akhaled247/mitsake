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

## HY-012 — Exact endgame in SearchAgent

- Status: **inconclusive** (EX-011, session 9).
- Claim: with bag empty, exact solve (≤6 rack tiles) improves search score-rate vs greedy by ≥0.10.
- Result: control 0.55, after 0.575 over 20 games; spread improved but below bar. See `EX-011_search_exact_endgame_results.md`.

## HY-013 — Equity-aligned opponent reply in SearchAgent

- Status: **inconclusive** (EX-012, session 10).
- Claim: opponent max-`equity` reply and `equity(our) − equity(reply)` rollout raises score-rate vs `HeuristicAgent` by ≥0.08 and paired spread by ≥12 over 40 games.
- Result: control 17–0–23 (score-rate 0.425), treatment 18–0–22 (0.450); paired mean spread +10.15 (SE 17.4). Win bar (≥22) not met.
- Default remains `max_score`; treatment via `--search-reply-eval max_equity`.

## HY-014 — Equity-aligned rollout utility on max_score reply path

- Status: **inconclusive** (EX-013, session 11).
- Claim: with `reply_eval="max_score"` unchanged, trial value `equity(our) − max_opponent_immediate_score` raises paired spread vs `HeuristicAgent` by ≥12 over 40 games and wins ≥22.
- Result: control 17–0–23 (mean spread −30.95), treatment 18–0–22 (−28.83); paired mean spread **+2.13** (SE 3.79). Only 3/40 games changed spread vs control. Win bar not met.
- Default remains `rollout_utility="legacy"`; treatment via `--search-rollout-utility equity_minus_reply_score`. Distinct from HY-013 (reply model).

## HY-015 — One-ply root playout spread

- Status: **preregistered** (EX-014, session 16). Not run. Not supported.
- Claim: on `reply_eval="max_score"`, when the root play empties the mover's rack and the bag cannot refill, scoring the trial as `move.score + 2 * opponent face value` and skipping the reply raises paired spread vs `HeuristicAgent` by ≥ 10 over 40 games, with the paired 95% interval's lower bound above 0.
- The control stays `legacy`. Nonterminal trials stay on the legacy expression. Opponent replies that go out are not part of this claim.
- Default remains `rollout_utility="legacy"` until the EX-014 bar is met. No match until the correctness tests in that preregistration pass.

## HY-004 — Exact endgame threshold

- Status: partially addressed (EX-011 uses threshold 6); broader bag-empty minimax not wired.
- Claim: below some unseen-tile count, minimax on the unseen multiset gains more points per game than the one-ply heuristic, at a time cost we can name.
- The solver must not receive the opponent's rack as a known fact.

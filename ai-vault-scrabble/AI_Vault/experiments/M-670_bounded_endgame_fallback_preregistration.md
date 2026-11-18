# M670 preregistration: symbolic fallback for bounded exact endgames

**Status:** preregistered before implementation, new data collection, and held-out label access.  
**Primary family:** Search structure and endgame solving.  
**Secondary family:** Evaluation, utility, and learned value models (frozen M669 candidate only).  
**Family route:** new primary family after M669 Evaluation/streak 1; selected from `M-669_post_disposition_three_family_slate.md`.  
**Scope:** opt-in bounded-solver diagnostic; no Macondo strength claim, production default, champion, or EX-182 change.

## Hypothesis

When the bag is empty and the bounded exact solver expires before completing any root action, selecting the legal fallback with the frozen M669 symbolic ranker will reduce exact root-action regret versus the current maximum-immediate-score fallback under the same deadline. Completed exact results must remain identical.

The fixed treatment expression is the M669 QD winner, unchanged:

```text
move_score - ((leave_tile_points / leave_count) + leave_tile_points + leave_tile_points)
```

Features retain M669 normalization: move score and leave face points divided by 50; leave count divided by 7; protected division returns the numerator when the denominator magnitude is below 1e-9. The ranker chooses the earliest legal action on ties, matching M669's `max((value, -index))` convention. Blank tiles have zero face points. The expression and candidate hash are loaded from the frozen M669 `program_freeze.json`; no refit or feature change is allowed.

## Competing explanations

1. **Useful bounded fallback:** the M669 ranker estimates terminal action value better than immediate score and improves decisions when exact work cannot finish.
2. **Regime shift:** the ranker's held-out edge on <=6-tile states does not transfer to the larger 7-10 tile combined-rack range where timeouts are more plausible.
3. **No realistic exposure:** exact solving completes or completes a root incumbent at nearly every realistic deadline, leaving few decisions where the fallback is used.
4. **Search dominates fallback:** when no root is complete, all available time is spent in move generation or the first branch; the choice of static fallback may have low practical decision value.

## Data and splits

- Generate deterministic local NWL23 Greedy-vs-Greedy games; these are not Macondo benchmark games or official promotion seeds.
- Reserve seeds `67010001-67010200`: first 100 for development/feasibility and next 100 for held-out confirmation, split by seed before exact values are computed.
- Retain at most the first reachable unfinished decision per game with empty bag and 7-10 combined rack tiles. Store full legal state and actual private racks for exact offline labeling. Never select states by solver outcome, fallback action, or runtime.
- Minimum before comparative scoring: 25 distinct development game groups and 25 held-out groups that satisfy the complete exact-reference and timeout-overlap criteria below. If a split misses this floor, report feasibility failure; do not expand seeds or change rack ranges after collection.
- Collection cap: 600 seconds. Collection failure retires the full block; no seed substitution.

## Treatment and control

- **Control:** current Rust bounded exact solver and current maximum-immediate-score legal fallback.
- **Treatment:** same solver, move ordering, clock, and arguments; only the fallback selector changes to the frozen M669 expression.
- Both arms set `preserve_completed_root_action=true`, so the fallback comparison is used only if the solver is incomplete and has no completed root-action incumbent. A completed root incumbent is returned identically in both arms. If the solve completes, both arms must return identical exact score and canonical action. For no-incumbent timeouts, this matches the current control fallback behavior; no default or production setting is changed.
- Test-only/opt-in implementation. No persistent production default changes.

## Runtime strata and feasibility gate

- Primary decision budget: **1,200 ms**, matching the frozen EX-182 decision-clock scale. Secondary descriptive budget: **6,000 ms**, the upper exploration allowance documented in the current owner decision. No other budgets may be added after runtime results are seen.
- Run both arms on each identical frozen state and stratum. Randomize execution order by frozen seed, use no parallel solver contention, and record wall time, completion flag, completed-root-action count, nodes, fallback action, and timeout phase (generation / first root / later root). A test-only diagnostic counter exposes the completed-root-action count; production APIs and defaults are unchanged.
- For every fallback action used in an incomplete run, apply that action and obtain its exact continuation value with the native exact solver. Obtain the exact root optimum independently by completing the same root solve without a deadline. Maximum per-root reference cap is 60 seconds; the total label/evaluation cap is 7,200 seconds.
- Cross-check the first five seed-ordered development root optima with the separate Python exact solver when it completes within the same per-root cap. Exact action legality and tile invariants are mandatory for all rows.
- **Feasibility is a hard stop:** before opening held-out values, require at least 25 development and 25 held-out game groups with a 1,200ms incomplete solve that has no completed root incumbent and whose exact root reference completes within 60 seconds. If this overlap is absent, dispose as `TIMEOUT_ORACLE_OVERLAP_INFEASIBLE`; do not relax clock, tile range, or oracle cap.

## Metrics, uncertainty, and advancement

- Primary metric: paired per-game exact regret reduction `control_regret - treatment_regret` at 1,200ms, averaged equally over eligible held-out game groups (one state per game). Bootstrap game groups with 10,000 PCG64 resamples, seed `6705001`, and report the two-sided 95% percentile interval.
- Report paired regret and incomplete/no-incumbent rates at 6,000ms descriptively; this stratum cannot replace the primary metric.
- Minimum support is 25 eligible held-out groups, as required by the overlap gate.
- Advance only to a separate strategic diagnostic if the treatment reduces mean held-out regret by at least **2.0 points**, its game-cluster 95% interval lower endpoint is **> 0**, and treatment is no more than **1.0 point worse** than control on any preregistered phase stratum with at least 10 groups. This diagnostic threshold does not authorize engine defaults, champion adoption, or official ladder claims.
- Falsify practical fallback value for this regime if the timeout/oracle overlap gate fails, if the candidate does not improve held-out regret, or if improvement is confined to development data. A result confined to the 6,000ms descriptive stratum does not pass.

## Correctness and source freezes

Before collection, freeze the M669 program-freeze bytes/hash, Rust bounded solver and binding, Python bridge, local game/lexicon/runtime versions, collector, fallback implementation, test suite, evaluator, and this protocol. Add tests proving both fallback modes return legal actions; completed exact results are identical; completed incumbents override the fallback; the treatment does not alter state, search order, or exact values; and protected-division/tie behavior matches the frozen expression.

The seed-ordered development root checks and complete action/score logs are frozen before any held-out labels are read. Held-out labels are generated only after implementation, source hashes, primary metric, and development feasibility are frozen. One evaluation attempt only; no reruns, replacement seeds, threshold changes, or held-out tuning. Preserve all failure artifacts. Record elapsed time by collection, root labeling, child labeling, and evaluation; report peak memory if captured, with no unregistered memory-based gate.

## External mechanism and transfer limits

Russell and Wefald's game-tree rational metareasoning treats search steps as resource-bounded decisions and evaluates their expected utility ([IJCAI 1989 paper](https://www.ijcai.org/Proceedings/89-1/Papers/053.pdf)). Conitzer and Sandholm formalize bounded deliberation allocation and its computational limits ([IJCAI 2003 paper](https://ijcai.org/proceedings/2003/157)). These general results motivate treating timeout fallback as part of the decision policy; they do not provide evidence that the M669 expression is useful in Scrabble or validate this fixed fallback comparison. No code is copied.

## Stop conditions and interpretation

Stop before comparative scoring on source mismatch, tile/action invariant failure, incomplete data, oracle disagreement, timeout/oracle infeasibility, or a total 7,200-second cap. Do not infer a strategic advantage from lower exact regret alone. A passing result supports only the registered bounded bag-empty timeout regime; a separate fresh competitive diagnostic and the existing promotion court remain necessary.

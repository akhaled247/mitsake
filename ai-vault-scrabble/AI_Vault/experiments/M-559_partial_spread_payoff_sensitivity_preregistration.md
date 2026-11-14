# M559 preregistration: bounded sensitivity to unresolved spread leaves

**Date:** 2026-11-13. **Class:** partial-game policy sensitivity; no strength claim.

## Motivation and hypothesis

M558 found 24 exact terminal go-out spreads in a 96-branch type-conditioned signaling game, while 72 nonterminal continuation values remain unresolved after M557 exact search failed at six seconds. The source's 2/3 policy uses win/tie/loss units and ignores spread. This experiment asks whether rack-conditioned policy conclusions are identified by known leaves when unknown branches span a conservative rule-derived final-spread interval.

Hypothesis: the maximin mixed policy is not identified by the 24 exact leaves over that interval. This tests whether known leaves constrain a policy conclusion; it does not estimate unknown values.

## Frozen model

1. Build a reduced normal-form game from M558's 12 critical rack types, each with conditional prior 1/12; root chooses 8K or H11 per rack type (2^12 deterministic contingent plans). After the observed root placement, the fixed opponent type chooses JELL N2 or 14B independently for each placement (four deterministic response policies).
2. Nature draws either remaining bag tile with its recorded physical probability (1/2 in each registered world). If M558 found one or more immediate go-outs, assign the branch the best settled spread among those go-outs; otherwise use the scenario's common unknown value. Other nonterminal continuation plays are omitted even when a go-out exists. All results concern this explicit reduced game only.
3. Bound unknown final spreads from the state after the recorded root/reply transitions. Validate that each branch has 12 remaining tiles. At most 12 future scoring plays can occur. A tile is worth at most 10; a word is at most 15 tiles; a word multiplier and newly placed tile multiplier are at most 3. Bound one play by one 15-tile main word plus at most seven 15-tile cross-words, each with at most 150 raw points multiplied by 9, plus the 50-point bingo: 10,850. Bound future scoring by 12 times this amount per player. Bound endgame rack adjustment in absolute spread by 240 (12 tiles, at most 10 points each, at most a twofold transfer). For each state's current score difference `d`, use `[d - 130440, d + 130440]`. This deliberately loose mathematical envelope is not a prediction. Evaluate each of three common completions at the lower endpoint, midpoint, and upper endpoint of a single validated interval; use the global minimum and maximum endpoints across unknown leaves for the common completion. These common completions do not cover arbitrary branch-specific uncertainty.
4. Solve each resulting 4096x4 zero-sum normal-form matrix with the frozen M555 LP implementation. Check row/column feasibility and primal/dual gap <=1e-7. For each rack, calculate the minimum and maximum H11 marginal over the full set of optimal row strategies, not one arbitrary equilibrium.
5. Compare per-rack equilibrium marginal intervals across the three common completions. A material sensitivity signal requires at least one rack whose intervals are separated by >=0.05 between two completions. Also report within-scenario interval widths. Do not compare against the source's 2/3 policy as a target.

## Falsification and interpretation

If any state fails the 12-tile invariant, derive the bounds from verified state data before running; otherwise do not execute. If the LP fails feasibility or gap criteria, the sensitivity runner fails. If no rack intervals separate by >=0.05, the common-completion sensitivity hypothesis is not supported (wide intervals still mean policy unidentified within a scenario). Separation means this reduced go-out-vs-unknown game is sensitive across common completions. It does not identify the full Scrabble policy, show which completion is correct, prove invariance for arbitrary branch-specific values, or establish that mixed play improves play.

No additional game tree, terminal outcomes, seeds, engine defaults, champion, EX-182 court, or strength claim. Do not build a competitive treatment from this diagnostic.

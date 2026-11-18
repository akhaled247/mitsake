# M612 preregistration: fixed-slot descriptor-cell root support

**Date:** 2026-11-14. **Primary family:** Root candidate generation and action support. **Secondary family:** none. **Family sequence:** the belief-state streak ends at four; M612 starts a different family (streak 1). **Class:** reused/opened M565 development-state mechanism test; no strength inference.

## Hypothesis

A fixed 12-slot archive that retains the best-equity legal move in each occupied score/leave-swing descriptor cell will cover more observed Macondo actions than E4+S8 while keeping exact one-ply equity regret small. This tests whether discrete behavior niches can preserve useful actions under the actual 12-root limit.

This mechanism is materially distinct from EX-262's `strategic_action_abstraction`: EX-262 first truncated discovery to high-equity/high-score moves, then selected up to 24 roots by maximin distance in a large feature vector. It showed no gain and had 28.8% higher confirm search time than control. M612 uses all already-generated legal plays, a fixed 12-root cap, deterministic score/leave quantile cells, and best-equity-per-cell selection. Do not reuse EX-262 seeds or tune its implementation.

## Frozen data and implementation

- Use all Macondo `SIMMING_BOT` play decisions with verified acting rack from the already-open M565 cohort, exactly as archived in its frozen turn stream. This is development-only data.
- Replay each board/rack and uniquely reconstruct the actual move from the board delta. Generate the complete legal move list and compute current Mitsake static equity for every move.
- Descriptor map: compute stable ascending ranks over the full legal list using `(score, tie_key)` and `(equity - score, tie_key)`. Assign `score_bin = min(3, floor(4 * score_rank / N))` and `leave_bin = min(2, floor(3 * leave_swing_rank / N))`, where rank is zero-based and N is legal-play count. The 12 cells are the Cartesian product of four score bins and three leave-swing bins.
- In each occupied cell, retain the move maximizing `(equity, score, tie_key)`. If fewer than 12 cells are occupied, fill vacant slots with the highest-equity unselected legal plays under the same stable ordering. Return at most 12 distinct legal plays. No target-action input is used by selection.
- Fixed comparators: current E4+S8 set (top 4 equity union top 8 score, deduplicated) and the top 12 by equity within the pre-existing EX-262 maximin pool (diagnostic comparator only; not a retest of EX-262 strength).

## Metrics and gates

Require at least 200 uniquely replayed Macondo plays from at least 15 game groups; otherwise report feasibility only. Primary metric: equal-game-weighted change in actual-action coverage, descriptor-cell archive minus E4+S8. Mechanism support requires mean gain >=2 percentage points and a 20,000-replicate game-cluster bootstrap 95% lower endpoint >0 (seed 612).

Quality/correctness gates: every selected move is in the full legal list; candidate count <=12; exact top-equity regret has mean <=2 points and 95th percentile <=8 points; no duplicate placement identities; coverage and equity regret are computed from the full legal list, never only the discovery set. Record occupied cells, actual-action coverage, candidate softmax mass, equity regret, overlap, selector runtime, and the old maximin comparator's metrics. All eligible positions remain included.

## Falsification and interpretation

Reject this descriptor-cell mechanism for further work if the primary support gate fails, if any legality/duplicate/cap check fails, or if either equity-regret ceiling is exceeded. If all mechanism gates pass, the result only justifies a separately preregistered fresh-seed equal-compute screen. It does not establish improved playing strength. Do not change production candidate pools, defaults, champion, or official EX-182 criteria.

## Prior evidence and source provenance

- M588: E4+S8 vs E4+S4 observed-action coverage gain +4.05pp, game-cluster CI [+2.62,+5.48]; support evidence only.
- M595/M596: adaptive E4+S8 cleared its absolute EX-182 gate, but fresh paired comparison vs union was inconclusive; shortlist displacement remains unresolved.
- EX-262: maximin `strategic_action_abstraction` had treatment-control spread -42.60 (approx. 95% CI [-109.6,+24.4]) and treatment search time 28.8% above control. Retire unchanged.
- Data source: M565 turn stream and analysis freeze, both hash-checked before execution. No Macondo/Quackle source is copied.


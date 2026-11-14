# M553 preregistration: fresh-history action-value replication

**Date:** 2026-11-13. **Class:** independent opened-state action-value mechanism replication; not strength/promotion evidence.

## Hypothesis

M552's immediate tactical result generalizes: on fresh states, the context-bound history-conditioned inference move has lower own score without enough reduction in exact-rack opponent best immediate reply score to beat uniform `SIMMING_BOT` on `own score - best reply score`. We also expect the component decomposition to distinguish own-score sacrifice from reply suppression.

## Frozen data and selection

- Collect ten new complete NWL23 games, seeds 20269728-20269737, with Macondo v0.13.9 `SIMMING_BOT` at 6s per move to avoid the M546 endgame failure. Keep M530 EX-182 3s settings, helper, lexicon, and one thread. 3,600s cap; no retries/replacements/pooling. Freeze collector and all runtime/data inputs before launch; exact replay required.
- Select the first chronological eligible position per game by the M548 rule: at least five prior search plays, bag >=25, immediately preceding row is a search-seat play using 1-6 tiles, and current row is a Macondo-to-move play. One per game, no replacements. Require at least eight eligible states for evaluation; otherwise classify feasibility failure without changing selection.
- Treatment: context-bound `SIMMING_INFER_BOT`, budget10, fixed seed, 3s decision context. Control: `SIMMING_BOT`, same helper/runtime, seed, threads and 3s allowance. Both move selectors receive only public history and their own rack. Exact history parity before each call. One call/arm/state, 20s per call, 300s combined cap.
- After moves are frozen, use the actual opponent rack only in a full-information clone to compute each move's own immediate score and the opponent's maximum legal immediate reply score.

## Outcomes and gate

Primary: treatment-minus-control proxy (`own score - exact-rack best immediate reply score`) by state. Replication support requires treatment better in at least 70% of eligible states and positive mean paired difference. Otherwise reject generalization of M552 proxy advantage. Report own-score and reply-score components descriptively, plus moves, parity, timing, and all state rows.

This deliberately narrow oracle omits leaves, draws, tempo, score context, policy uncertainty, and whole-game outcomes. Even a pass only supports this tactical mechanism on the sampled position distribution; it does not establish playing strength. No evaluator tuning, promotion, or defaults/champion change.

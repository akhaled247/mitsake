# M552 preregistration: posterior-guided move choices versus exact-rack reply oracle

**Date:** 2026-11-13. **Class:** opened-state action-value mechanism diagnostic; no strength confirmation.

## Hypothesis

History-conditioned rack inference changes some Macondo move choices, and those choices reduce the opponent's exact-rack best immediate reply score relative to the uniform-rack `SIMMING_BOT` control under the same 3s decision allowance.

## Frozen procedure

- Use all nine M548 states, unchanged order and no exclusions. Treatment move is the already recorded context-bound `SIMMING_INFER_BOT` output (budget10, fixed seed, 3s). Collect one fresh `SIMMING_BOT` control decision per state with the same helper/runtime, seed, threads, and 3s deadline. Exact GCG/CGP parity preflight before each control call. 20s per call, 120s total; no retries.
- Reconstruct each full game state from its M547 seed/turn trace. Keep the true opponent rack hidden from both move-selection calls. After recording each move, apply it to a full-information state copy and compute the opponent's maximum immediate legal play score with the exact actual rack.
- Primary tactical proxy: own immediate move score minus exact-rack best immediate reply score. Compare treatment-control per state. Also report move identity changes, own score, reply score, parity, wall and context.

## Gate and limits

Directional mechanism support requires treatment proxy greater than control in >=6/9 states and positive mean paired difference. This is a one-reply tactical proxy on opened states; it omits leave equity, future draws, and full-game value. It cannot establish playing strength. A positive result requires a fresh held-out action-value test before any competitive panel. No defaults/champion changes.

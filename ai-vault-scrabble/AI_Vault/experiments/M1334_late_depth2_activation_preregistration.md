# M1334 — late-game depth-two activation

## Question

On fresh public late-game roots, does 6×4 depth-two search change the selected action relative to 6×4 depth one often enough to justify a held-out terminal-value screen? M1275's broad depth-two screen was negative on mixed/early/middle states; this route is restricted to bag 0–19 based on the M1332 late stratum, and it tests an additional reply ply rather than more depth-one samples.

## Frozen activation method

- Use the first eligible bag 0–19, board-size ≥10 public view from fresh max-score self-play games with seeds 13340001–13340032.
- Compare 6 candidates ×4 trials at rollout depth 1 vs depth 2, same per-root seed, equity pool, max-score reply evaluator, pair-trial sampling, 1,800 ms inner cap, 2,000 ms total decision deadline, 20 ms reserve, exact-endgame threshold 6, and score-sacrifice guard.
- Require at least 30/32 complete pairs, at least 8 changed actions, and depth-one fallback on no more than 25% of complete depth-two decisions. Record elapsed call time, depth-two full trials, fallbacks and cap status. Persist only hashed root IDs and numeric diagnostics, never move identities, hidden racks, boards or outcomes.
- No terminal worlds are generated at this stage. If activation fails or depth two mostly falls back, close without outcomes.

## If activation passes

Run a separate preregistered held-out local terminal screen on these roots: 12 fresh physical worlds per changed root, paired forced actions, same pinned Macondo Zig v1.0.8+NWL23 continuation and 2,000 ms per decision, all-root 32-cluster estimate including exact zeros. Positive mean MP and a positive 95% cluster-bootstrap lower bound are required before any fresh-seed fair-clock Macondo panel. No source/default change follows activation alone.

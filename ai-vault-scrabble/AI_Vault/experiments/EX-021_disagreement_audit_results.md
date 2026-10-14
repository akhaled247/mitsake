# EX-021 results — disagreement audit

Recorded 2026-10-13. No strength claim. Branch **1** from the preregistration.

Native, 4 games, seed base 20261120. 117 decisions with a play, 109 rollout, 8 exact.

| Rate | Value | Gate |
| --- | --- | --- |
| `O` override / rollout | **0.596** (65/109) | ≥ 0.20 → branch 1 |
| `C` heuristic outside top 6 | **0.000** (0/117) | not reached |
| `A` search notation = heuristic | **0.419** (49/117) | not reached |

Search often plays a move other than the equity-best play. The heuristic's move was inside the top 6 every time, so a higher candidate cap is not the next lever. Depth-2 stays waiting.

Next id: one-ply equity lead floor (EX-022). The floor is not chosen in this file.

Artifact: `EX-021_disagreement_audit_2026-10-13.json`.

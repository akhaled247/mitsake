# M-424 results: exact minimax parent/child consistency

## Disposition

**Consistency failed on the registered training state.** Canonical snapshot: turn/player 1, racks P0 `CI`, P1 `?ENT`, scores 433?368, empty bag. The uncapped native solver reports root value ?38 and selects a legal play that ends immediately at ?38. A different legal root action, the M423 fallback, has exact child utility ?24. Since the root player is maximizing, the reported root value cannot be correct if both evaluations use the same state and rules.

Both actions validate against Python's legal root moves. The native root result used 172,087 nodes; the fallback child used 928 nodes. The same values reproduced after the source/preregistration hashes were frozen. An earlier diagnostic execution occurred before freeze because its first command used an incorrect working directory; that attempt is explicitly excluded, and the frozen rerun reproduces the anomaly.

## Consequence

The uncapped native exact solver is not currently a trustworthy oracle for fallback regret or candidate strength. This finding does not show which component is wrong: alpha-beta/transposition handling, action enumeration, terminal scoring, or utility comparison remain possible. Do not promote or rely on exact endgame outputs until an independent audit localizes and fixes the discrepancy.

## Next

M425 compares the canonical state with the independent Python exact solver, then checks whether both root actions are present and what each implementation assigns to their child states. Keep to the same training state; no test split or strength claim.


## Correction after M-428/M-429 (2026-11-11)

The earlier child comparison used `solve_exact(child, root_player=original_player)` even though the opponent was to move. The root solver's action-selection loop maximizes at its root, so this call maximized for the wrong player. It was not a valid minimax continuation. Solving from `child.turn` and negating when needed yields fallback child utilities ?58, ?47, and 40 on the three states, against root values ?38, ?38, and 40. Correct regrets are 20, 9, and 0, all nonnegative. The apparent minimax counterexample is withdrawn. M-428/M-429 records supersede the prior interpretation; raw historical outputs remain for provenance.

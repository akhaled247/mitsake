# M1327 protocol amendment 01 — terminal rackout score validation

Registered before any M1327 aggregate outcome was written or inspected.

The initial runner stopped at its transition-score integrity check after `Game.apply` had completed a rackout. Under the registered WESPA double-settlement rules, the score-total delta on the rackout turn includes both the played move and the subsequent rack settlement, while the parsed `Move.score` is only the move score. The runner incorrectly equated those quantities. This is a validator defect, not a game or policy difference.

Correction: compare `Move.score` to `game.history[-1]["score"]`, which records the applied move score before settlement; terminal spread continues to include the full WESPA settlement. Replay and adapter smoke use the same corrected check. No sample outcomes or aggregate metrics from the failed process were read, persisted, or used to change any rule, root, action, world count, gate, or analysis. The fixed runner restarts the unchanged registered M1327 protocol and seed namespaces. All other registered conditions remain frozen.

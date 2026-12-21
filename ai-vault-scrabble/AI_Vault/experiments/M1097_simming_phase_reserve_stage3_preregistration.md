# M1097 stage 3: difficult bag-empty proof check

This addendum is frozen before the stage-3 helper call. It does not change stage-1 or stage-2 criteria or authorize a game.

The stage-2 exact proof completed in 33.7ms on a six-tile total position, so it does not answer whether the larger exact slice helps on a demanding endgame. Use the disjoint M1074 actor-only public view at seed 20301607/game 1/turn 19: bag empty, rack `AAELPVZ`, opponent rack size 7, scores 383–333 (14 tiles remain). Give `SIMMING_BOT` at most 45 seconds from the simulated 60-second actor bank; preserve at least 15 seconds. Count proof only when helper telemetry is uncancelled and the emitted action is legal. A capped line is not proof. If capped, call `SIMMING_BOT_NO_EG` with a 2.5-second cap and accept it only as a labeled legal static fallback. This stage decides if the exact-search route is ready for a feasibility pair. No game seed or game invocation is authorized by this diagnostic.

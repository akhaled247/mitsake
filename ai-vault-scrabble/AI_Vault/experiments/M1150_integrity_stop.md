# M1150 sequence audit integrity stop

**Status: original M1150 classifications invalid; no inference.** The script computed the score lead from the current actor's seat, then applied every action's score as though that value were always Mitsake's lead. On Quackle turns this mixed coordinate systems, invalidating crossover and terminal-adjustment classifications. The frozen 20-game cohort and M1149 entry leads are intact; no source/default/seed changed.

The initial attempted repair also failed: it held a physical seat index constant even though trace scores rotate to `[actor, opponent]`. Thus `M1150_corrected_sequence_results.json` is invalid too. The corrected M1149 score audit changes the positive-entry-loss cohort from 20 games to five, so the registered M1150 20-game sequence analysis is inapplicable and is closed with no inference. No actor-relative M1150 rerun was performed. All original outputs remain preserved; no criteria were changed.

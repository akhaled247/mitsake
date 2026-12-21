# M1199 integrity stop

Macondo v1.0.8 rejected the autoplay config before starting a game: its protobuf parser reports `simThreads` as an unknown field. The v1.0.8 `AutoplayPlayerConfig` reserves `sim_threads`; the latest bot configuration does not expose that control. No game, decision, or outcome was produced. Development seed `118500611` remains unused for gameplay. No retry or inference is permitted under M1199. A new preregistration must use only fields accepted by the pinned v1.0.8 schema and disclose the one-game-thread configuration.

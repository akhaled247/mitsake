# M489 collection failure ? block retired

M489 was preregistered for 20 games on seeds 20268228?20268247 with a 1.2-second Macondo decision context and a 14,400-second total cap. Seven games completed (seeds 20268228?20268234); game 8 (seed 20268235) was partial when the opponent failed. The preregistration explicitly retires the entire block for any cap breach or incomplete game; no strength analysis is valid and the remaining seeds are not reused.

Macondo v0.13.9 `SIMMING_INFER_BOT` reached its context deadline in an endgame path. Its helper logged `context deadline exceeded`, then panicked in `ai/bot/elite.go:endGameBest` on an empty candidate list. The game collector exited before writing a complete results panel. This is a wrapper/opponent feasibility failure under the frozen budget, not evidence for or against the playing-strength hypothesis. Completed and partial-game turn summaries are retained only as diagnostics in `M-489_partial_diagnostic.json`; full public turn telemetry is in `M-489_turns.jsonl`.

Follow-up changes only the exploratory budget: the next fresh screen will give both Mitsake and Macondo a matched 3,000ms decision cap, retaining the same algorithms otherwise. It remains a separate frontier screen and does not alter the official court.

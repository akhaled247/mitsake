---
title: Context-bound helper stock v0.13.9 compile
audience: agent
agent_load: default
date: 2026-12-06
---

# Context-bound helper vs stock Macondo v0.13.9

Removed broken `replace github.com/domino14/macondo => .tools/macondo-v0.13.9-context-bound`. Kept local `frand` replace. Omitted `aibot.InferenceDiagnostics` / `LastInferenceDiagnostics`. Kept BestPlay, BestPlayDetails, LastInferenceCount, ScoreLastInference, BotConfig inference env, METRICS_JSON required `bestplay_elapsed_ns` + `context_error`.

`go test ./...` in `mitsake/cmd/macondo-cgp-bot-v0.13.9-context-bound`: **ok** 0.284s. TEMP build SHA-256 `5db4e8ff3205998326111cd751d7067e8cfbd56113c08d9d990fa5569a7706e7`. One seedless SIMMING_BOT CGP via `macondo_bot_play` (`macondo_data_dir=.tools/macondo-v0.13.8`): returncode **0**, timeout **false**, env bind DIR=install root DATA=`data` child, NWL23.kwg SHA-256 `3e74af981fdd974e107283f686da0fe4b7ec84ad0d825d444330c338c33b91ba`. Move not stored. No seeds, match, or engine Python/Rust edit.

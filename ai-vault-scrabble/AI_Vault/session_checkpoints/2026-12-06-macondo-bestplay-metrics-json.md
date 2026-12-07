---
title: Opt-in Macondo BestPlay METRICS_JSON wall
audience: agent
agent_load: default
---

# 2026-12-06 Macondo BestPlay helper telemetry (not a strength cycle)

## Decision

Reuse pinned context-bound helper stdout `METRICS_JSON` (`bestplay_elapsed_ns`, `context_error`) with no Go/helper change. Optional `on_bestplay_metrics` on `macondo_bot_play` (default None, still `list[str]`). Match flag `collect_macondo_bestplay_wall=False`; CGP oracle only, rejected before `Game.new`. Invalid telemetry is `MacondoBestPlayTelemetryError`; subprocess failure is checked first and is never replaced by helper-wall estimates. **No champion/default change. No seeds. No panel. No commit.**

## Fields (opt-in only)

- `macondo_bestplay_wall_ms_by_decision`
- `macondo_bestplay_wall_ms_total`
- `macondo_bestplay_context_errors`

Prior `collect_decision_wall` E2E keys unchanged.

## Helper build follow-up

The instrumented helper under `mitsake/cmd/macondo-cgp-bot-v0.13.9-instrumented` also emits this JSON record when `MACONDO_BOT_BESTPLAY_METRICS_JSON=1`. The Python client sets that flag only for callers requesting telemetry. The helper records elapsed wall time and context status immediately after `BestPlay` returns. Its existing legacy timing line and play output are preserved.

The final Windows amd64 build succeeded offline using Go 1.27.2, `CGO_ENABLED=0`, `go build -mod=readonly -trimpath`, cached `github.com/domino14/macondo v0.13.9` (`h1:zpTq7osjP3oau3C9Y4v3iP/oqaHpZHNqHBDpjJ/KCrU=`), and the repository's `frand-seedable` replacement. Binary SHA-256 is `ceae5bf3609af2abab9737fbc5d28f855e211947233f2d3acea2b90c1178b1c2`. The binary remains a local temporary artifact and was not executed with a lexicon. Full helper `go test -mod=readonly ./...` passed in 0.276 seconds. The two targeted Python modules passed all 8 tests.

Keep helper `BestPlay` wall separate from wall around the full `choose` call. A competitive result still needs a verified data path, matched workers and settings, reliable hosting, and cleared NWL23 rights.

## Real subprocess smoke

The final helper executed two fixed empty-board CGP requests through `macondo_bot_play` with `NO_LEAVE_BOT`, a generated 28-byte one-word graph (`QI`), the standard English tile distribution, and one worker. The isolated data path resolved the toy KWG on disk before execution. The helper returned `8G QI` with and without telemetry. Only the opted-in call produced a timing callback, with a valid integer of `0` ns and an empty context error. The position is too small to estimate typical decision time. No production graph, leaves, games, or official seeds were used. The temporary evidence is in `mitsake-macondo-toy-timing-smoke-a5aa13b3/smoke_result.json` under the Windows temp directory.

## Test

`mitsake/.venv` `pytest tests/test_macondo_bestplay_wall.py tests/test_macondo_decision_wall.py -q` — **7 passed**. Toy lexicon; mocked subprocess; no NWL23, logs, JSON artifacts, or official seeds.

## Files

- `mitsake/scrabble_engine/macondo_client.py`
- `mitsake/scrabble_engine/macondo_match.py`
- `mitsake/tests/test_macondo_bestplay_wall.py`

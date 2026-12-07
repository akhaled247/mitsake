---
title: Stock helper opt-in METRICS_JSON BestPlay wall
audience: agent
agent_load: default
---

# 2026-12-06 stock-pinned helper METRICS_JSON opt-in (not a strength cycle)

## Decision

Pinned `mitsake/cmd/macondo-cgp-bot-v0.13.9-instrumented` keeps the legacy `METRICS` line, PLAY, and error path. When `MACONDO_BOT_BESTPLAY_METRICS_JSON=1`, it also prints one `METRICS_JSON` object with exactly `bestplay_elapsed_ns` (existing BestPlay counter) and `context_error` (empty if `ctx.Err()` is nil). Headers now say v0.13.9. `macondo_bot_play` sets that env on the child only when `on_bestplay_metrics` is set; otherwise it removes inherited opt-in. **No champion/default change. No seeds. No panel. No commit. Helper not executed against a lexicon.**

## Test / build

- `go test -mod=readonly -count=1 .` in the helper module, `GOPROXY=off GOSUMDB=off GOTOOLCHAIN=local CGO_ENABLED=0`: **ok** `github.com/scrabble-ai/macondo-cgp-bot` 0.294s
- `go build -mod=readonly -trimpath` same env: artifact `C:\Users\abdul\AppData\Local\Temp\macondo-cgp-bot-metrics-json-beaa44abe2d24408823ae6913974e578\macondo-cgp-bot.exe`
- SHA-256 `5BCB2E3B1BC8F00E5773EA0FF08508CE1D6A9532E10629A73B48DA1B67F3E120`
- `go version -m`: path `github.com/scrabble-ai/macondo-cgp-bot`; dep `github.com/domino14/macondo v0.13.9`; `CGO_ENABLED=0`; `-trimpath=true`; `vcs.modified=true`
- `mitsake/.venv` `pytest tests/test_macondo_bestplay_wall.py tests/test_macondo_decision_wall.py -q` — **8 passed**. Mocked subprocess; no NWL23, logs, JSON artifacts, or official seeds.

## Files

- `mitsake/cmd/macondo-cgp-bot-v0.13.9-instrumented/main.go`
- `mitsake/cmd/macondo-cgp-bot-v0.13.9-instrumented/main_test.go`
- `mitsake/scrabble_engine/macondo_client.py`
- `mitsake/tests/test_macondo_bestplay_wall.py`

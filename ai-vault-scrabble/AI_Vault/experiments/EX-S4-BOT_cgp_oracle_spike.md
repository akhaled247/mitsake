# EX-S4-BOT — Macondo non-HASTY CGP oracle spike

**Status:** **FAST LADDER OK** — NO_LEAVE + all level bots via helper (**A-8**). Rung 3 HASTY+EG **SKIP** (**D-S4-HPEG**). Simming/elite wired but long-timeout smoke only.

## Question

Can Macondo v0.13.8 expose `BotRequest.BotCode` moves from a CGP snapshot without autoplay (fair EX-043 protocol)?

## Method

- Enumerated Lua bindings via `probe_api.lua`: `gen`, `commit`, `elite_play`, `sim`, … — **no** `bot_play(code)`.
- Go Lambda path (`NewBotTurnPlayerFromGame` + `BestPlay`) exists but is not wired to the local Lua shell.
- Static bots (`NO_LEAVE_BOT`, `LEVEL*`) require `BestPlay` with bot-specific equity calculators (`ai/bot/bot_player.go`).

## Result

**CGP-feasible today:** `HASTY_BOT` only (`gen` rank 1 ≈ hastyplay).

## Disposition

Do not label `gen`+#1 panels as `NO_LEAVE_BOT` or level bots. Next engineering options (not started):

1. Upstream Macondo Lua binding for `BestPlay(bot_code)` on loaded CGP.
2. External one-shot binary (out of repo) calling the same Go API as Lambda — still **external process**, not source import.

## Cross-discipline

Partial observability of opponent policy: without π_o(s), empirical win rate vs named bot is **undefined** — analogous to evaluating a POMDP agent against an unmodeled opponent.

# Macondo CGP bot helper (`macondo-cgp-bot`)

**Pin:** Macondo **v0.13.8** / commit `14c080b57608` (same as `.tools/macondo-v0.13.8`).

## Purpose

Fair per-turn oracle for static Macondo bots (`HASTY_BOT`, `NO_LEAVE_BOT`, …) on a **CGP snapshot** without autoplay. Implements the same Go path as Macondo Lambda (`cgp.ParseCGP` → `ai/bot.NewBotTurnPlayerFromGame` → `BestPlay`). No Macondo source is vendored under `ai-vault-scrabble/`; only this thin `cmd/` wrapper.

## Install path

| Artifact | Path |
| --- | --- |
| Binary (Windows) | `C:\GitHub\scrabble\.tools\macondo-cgp-bot.exe` |
| Data / lexicon | `.tools/macondo-v0.13.8/` (`ENABLE1.kwg`, `data/`, config) |

Set `MACONDO_DIR` to the Macondo release directory when invoking the helper (Python client does this).

## Build

Requires Go ≥ 1.23 and network for module download on first build.

```powershell
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")
cd C:\GitHub\scrabble\ai-vault-scrabble\cmd\macondo-cgp-bot
go build -o C:\GitHub\scrabble\.tools\macondo-cgp-bot.exe .
```

Record built module version in panel JSON as `opponent_version`: `v0.13.8+cgp-bot-helper`.

## CLI contract

| Input | Source |
| --- | --- |
| CGP line | `CGP_FILE` env (path to one-line CGP) or argv[1] |
| Bot code | `MACONDO_BOT_CODE` env or argv[2] (e.g. `NO_LEAVE_BOT`, `HASTY_BOT`) |
| Macondo data | `MACONDO_DIR` env — absolute path to `macondo-v0.13.8` |

**Stdout (success):** one line `PLAY: <ShortDescription>` where `ShortDescription` matches Macondo `move.Move` (e.g. `8D HELLO`, `(Pass)`, `(exch ABC)`).

**Exit:** 0 on success; non-zero on parse/config/BestPlay errors.

**Timeout:** context deadline derived from CGP `tmr` opcode when present, else ≤ 180 s (Lambda parity).

## Python

`scrabble_engine.macondo_client.macondo_bot_play` writes CGP to a temp file, sets `CGP_FILE`, `MACONDO_BOT_CODE`, `MACONDO_DIR`, `MACONDO_BOT_TIMEOUT_SEC`, runs the helper, parses `PLAY:` lines.

Opponent registry (`scrabble_engine.macondo_opponents`) maps every inventory id except Lua **HASTY** to a `BotCode` (elite → `SIMMING_BOT`). Panel: `--macondo-opponent macondo-level3-common`, etc.

## Smoke all bridges

```powershell
cd ai-vault-scrabble
python scripts/validate_macondo_cgp_all_bots.py
```

Subset (fast bots only):

```powershell
python scripts/validate_macondo_cgp_all_bots.py --opponent macondo-level1-common --opponent macondo-level5-prob
```

## Parity gate (A-6)

Seeds `20261701`–`20261703`: `HASTY_BOT` helper must match Lua `gen` rank 1; `NO_LEAVE_BOT` must differ from `HASTY_BOT` on ≥1 sampled CGP (`scripts/validate_macondo_cgp_bot.py`).

## Fast oracle smoke (A-8)

All **panel-ready** static / level bots (10 ids; excludes `macondo-hasty-plus-eg` and simming rungs):

```powershell
cd ai-vault-scrabble
python scripts/validate_macondo_cgp_all_bots.py --fast-only
```

Rung 3 (`HASTY_PLUS_ENDGAME_BOT`) stays **not panel-ready**: Macondo v0.13.8 `eliteBestPlay` panics on opening positions (nil `simmer`). Ladder climb skips to `macondo-level1-common` (**D-S4-HPEG**).

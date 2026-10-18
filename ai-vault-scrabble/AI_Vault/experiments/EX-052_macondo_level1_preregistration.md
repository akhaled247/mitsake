# EX-052 — S4 ladder rung 4 (`macondo-level1-common`) prefix panel

Status: **preregistered** before run (`S4-CLIMB-IMPROVE` C-1).

## Hypothesis

Champion `SearchAgent` (rust depth-1, 6×4, legacy) yields a **classifiable** 10-game prefix vs `macondo-level1-common` (`LEVEL1_COMMON_WORD_BOT` via CGP helper) per `classify_prefix_panel`.

## Protocol

- EX-043 CGP bot-format; Macondo v0.13.8; ENABLE1.kwg
- Opponent: `macondo-level1-common` / `oracle=cgp_bot`
- Harness: `scripts/s4_macondo_climb.py` → `ex043_macondo_panel.py`
- Engine: `SCRABBLE_ENGINE=rust`

## Seeds

| `base_seed` | `games` | Game seeds |
| --- | --- | --- |
| `20261951` | 10 | `20261951` … `20261960` |

Registered in `docs/plan/benchmark-seeds.md` (EX-052 block).

## Gates (fixed pre-run; S4 defaults)

| Label | Rule |
| --- | --- |
| crushed | mean spread ≤ −40 **or** score_rate ≤ 0.15 |
| significant_loss | mean ≤ −8 and CI upper < 0 |
| significant_win | mean ≥ +8 and CI lower > 0 |
| ambiguous | else (treat as loss for loop) |

## Success (ladder probe)

| Outcome | Rule |
| --- | --- |
| **Artifact** | JSON + results md with mean spread, CI, wall, `git_revision` |
| **Gate** | `classify_prefix_panel` label recorded |
| **Non-goals** | Champion default change from panel alone |

## Preconditions

- Helper: `.tools/macondo-cgp-bot.exe`
- Rung 3 `macondo-hasty-plus-eg` **SKIP** (**D-S4-HPEG**)

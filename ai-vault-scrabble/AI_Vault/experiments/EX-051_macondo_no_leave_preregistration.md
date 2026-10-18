# EX-051 — S4 ladder rung 2 (`macondo-no-leave`) prefix panel

Status: **preregistered** before run (Track A A-7).

## Hypothesis

With CGP bot helper (`macondo-cgp-bot`, `BestPlay(NO_LEAVE_BOT)`), champion `SearchAgent` (rust depth-1, 6×4, legacy) achieves a **classifiable** 10-game prefix outcome vs `macondo-no-leave` per `classify_prefix_panel` — not necessarily a win (ladder probe only).

## Protocol

- EX-043 CGP bot-format; Macondo v0.13.8; ENABLE1.kwg
- Opponent: `macondo-no-leave` / `NO_LEAVE_BOT` via `oracle=cgp_bot`
- Harness: `scripts/s4_macondo_climb.py` → `ex043_macondo_panel.py`

## Seeds

| `base_seed` | `games` | Game seeds |
| --- | --- | --- |
| `20261941` | 10 | `20261941` … `20261950` |

Registered in `docs/plan/benchmark-seeds.md` (S4 block).

## Success (ladder probe, not adoption)

| Outcome | Rule |
| --- | --- |
| **Artifact** | JSON + results md with mean spread, CI, wall, `git_revision` |
| **Gate** | `classify_prefix_panel` label recorded; no threshold edits after results |
| **Non-goals** | Champion default change; claiming NO_LEAVE ≡ HASTY |

## Preconditions (engineering)

- A-6 smoke: `validate_macondo_cgp_bot.py` exit 0
- Helper: `.tools/macondo-cgp-bot.exe` built per `docs/plan/macondo-cgp-bot.md`

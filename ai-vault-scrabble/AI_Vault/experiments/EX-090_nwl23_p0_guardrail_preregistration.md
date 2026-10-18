# EX-090 — NWL23 P0 guardrail (search vs heuristic)

Status: **preregistered** before run.

## Hypothesis

After NWL23 infra (**D-NWL23-SUPERSEDE**), champion `SearchAgent` (rust depth-1, 6×4, legacy rollout) on **default NWL23 lexicon** reproduces a measurable internal baseline vs `heuristic` on a **new** held-out block. **Guardrail only** — not a Macondo ladder or adoption court.

## Protocol

- Harness: `scripts/run_strength_panel.py`
- `SCRABBLE_ENGINE=rust` (via `--search-engine rust`)
- Default lexicon (`lexicons/nwl23.txt`); no kwargs override

## Seeds

| `base_seed` | `games` | Game seeds |
| --- | --- | --- |
| `20262231` | `40` | `20262231` … `20262270` |

Registered in `docs/plan/benchmark-seeds.md` (NWL23 P0 block).

## Success (guardrail)

| Outcome | Rule |
| --- | --- |
| **Artifact** | JSON under `AI_Vault/experiments/` + this results md |
| **Gate** | Record mean spread, CI, wall; compare informally to ENABLE P0 (+4.0, EX-070) |
| **Non-goals** | `CHAMPION_REGISTRY` change; SC-1 paired promotion |

## Runtime

If projected 40-game wall **> 1200 s**, STOP per vault (not expected on heuristic panel).

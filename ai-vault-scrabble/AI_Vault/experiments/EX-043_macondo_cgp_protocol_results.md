# EX-043 — Macondo CGP protocol fix + SC-2 prefix retry

**Status:** PREFIX **REJECT** (kill rule) — main sample not run. **Protocol gate PASS** (≥95% rank-1 apply on smoke seeds).

## Intervention

CGP export uses Macondo `ToCGP(formatForBot)` semantics (`game_to_cgp` hides opponent rack). Move oracle reads `GEN_TABLE` from Lua (`macondo.gen` return) with gen rank 1–10 legal fallback on our board.

## Environment

| Item | Value |
| --- | --- |
| Macondo | `v0.13.8` win64 (`C:\GitHub\scrabble\.tools\macondo-v0.13.8`) |
| Source pin | `14c080b57608` |
| Lexicon | **enable1** — `ENABLE1.kwg` |
| Opponent | Macondo HASTY (gen + commit `#1`) |
| Protocol | `docs/plan/bench-external-protocol.md`; CGP bot-format |

## Compatibility smoke (3 games)

| Seed | Macondo turns | rank1_rate |
| --- | --- | --- |
| `20261701` | 13 | 1.000 |
| `20261702` | 12 | 1.000 |
| `20261703` | 13 | 1.000 |

Command: `python scripts/validate_macondo_cgp_compat.py --seed <seed>`

## Prefix (10 games)

| Field | Value |
| --- | --- |
| Seeds | `20261711` … `20261720` |
| W–D–L | **6–0–4** |
| Mean spread (search − Macondo) | **−4.9** |
| 95% CI (artifact) | **−71.4 to +61.6** |
| Wall time | **290.6 s** |
| git HEAD | `4ee5c1e54821204ae6d306fb7bbf45caa061940d` |
| Lexicon label | `enable1` |

**Kill rule:** prefix mean spread ≤ 0 → **STOP** (no main). **Triggered.**

## Artifacts

- `bench-external/EX-043_macondo_prefix_20261711_10games.json`

## Command

```text
python scripts/ex043_macondo_panel.py --base-seed 20261711 --games 10 \
  --json-out AI_Vault/experiments/bench-external/EX-043_macondo_prefix_20261711_10games.json --overwrite
```

## SC-2

**Not met** — fair CGP protocol does not change outcome enough: prefix mean spread ≤ 0 vs Macondo HASTY on ENABLE1.

## Comparison to EX-042

| EX | CGP opponent rack | Prefix mean spread |
| --- | --- | --- |
| EX-042 | visible (invalid for bot) | −3.6 |
| EX-043 | hidden (bot-format) | −4.9 |

Under-reported strength from perfect information is **not** the primary gap; champion search at depth-1 legacy rollout remains behind Macondo HASTY on this panel.

## Next (vault discipline)

- **Quackle** pin `35e11bb21a3b` requires new `EX-###` + ENABLE-fair lexicon mapping (not mixed with this intervention).
- **Macondo SIMMING_BOT** or engine budget changes need separate prereg; do not retune HY-001 or rerun EX-036 `max_equity` per roadmap guard.

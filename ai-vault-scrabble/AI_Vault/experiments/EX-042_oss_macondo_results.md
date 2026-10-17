# EX-042 — OSS vs Macondo (SC-2)

**Status:** PREFIX **REJECT** (kill rule) — main sample not run.

## Environment

| Item | Value |
| --- | --- |
| Macondo | `v0.13.8` win64 (`C:\GitHub\scrabble\.tools\macondo-v0.13.8`) |
| Source pin | `14c080b57608` (vault review); runtime release **v0.13.8** |
| Lexicon | **enable1** — `ENABLE1.kwg` built from `lexicons/enable1.txt` via `wolges buildlex` |
| Opponent | Macondo HASTY (gen rank 1–10 with legal-move fallback) |
| Protocol | Our engine owns bag/RNG; Macondo CGP oracle per turn (`scrabble_engine/macondo_*`) |

## Pilot (lexicon + bridge)

- Seed `20261681`, 1 game: spread **+64**, wall **22.1 s**, `end_reason=playout`.

## Prefix (10 games)

| Field | Value |
| --- | --- |
| Seeds | `20261681` … `20261690` |
| W–D–L | **6–0–4** |
| Mean spread (search − Macondo) | **−3.6** |
| 95% CI (normal approx) | **−61.2 to +54.0** |
| Wall time | **242.8 s** |
| git HEAD | `4ee5c1e54821204ae6d306fb7bbf45caa061940d` |
| Lexicon label | `enable1` |

**Kill rule:** prefix mean spread ≤ 0 → **STOP** (no main 10). **Triggered.**

## Artifacts

- `bench-external/EX-042_manifest_20261681.json`
- `bench-external/EX-042_macondo_prefix_20261681_10games.json`

## Command

```text
python scripts/ex042_macondo_panel.py --base-seed 20261681 --games 10 \
  --json-out AI_Vault/experiments/bench-external/EX-042_macondo_prefix_20261681_10games.json --overwrite
```

## SC-2

**Not met** — prefix panel does not show mean spread > 0 vs Macondo HASTY on ENABLE1.

## Next (outside kill path)

- Stronger Macondo bot (`SIMMING_BOT`) with preregistered wall-time gate, or engine improvements before re-panel.

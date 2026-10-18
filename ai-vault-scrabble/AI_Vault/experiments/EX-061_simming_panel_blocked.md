# EX-061 — simming panel (blocked)

**Status:** **BLOCKED** — full-game panel aborted on move query.

## Error

`macondo-cgp-bot` cannot load `data/strategy/default/leaves.klv2` for ENABLE1 during `SIMMING_BOT` play mid-game.

Opening smoke (`validate_macondo_cgp_all_bots.py` without `--fast-only`) **passes** on one CGP; multi-turn panels require leave files not present under `.tools/macondo-v0.13.8/data/strategy/`.

## Implication

**S4-TOP** (`macondo-fast-ml` and simming rungs **EX-061–065**) cannot complete until Macondo strategy data is vendored per lexicon (see Macondo `dataloaders/leaves.go`).

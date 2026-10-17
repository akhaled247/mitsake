# Session 42 — EX-043 CGP protocol + prefix (2026-10-16)

## rev

`4ee5c1e54821204ae6d306fb7bbf45caa061940d` (dirty)

## Slice

1. Fixed Macondo move oracle: Lua prints `GEN_TABLE` from `macondo.gen("10")`; Python parses rank 1–10 (handles exchange/pass via gen table).
2. Compat smoke seeds `20261701`–`20261703`: rank1_rate **1.0** each.
3. EX-043 prefix 10 games `20261711`–`20261720`: W–D–L **6–0–4**, mean spread **−4.9**, wall **290.6 s** → prefix **REJECT** (kill rule).

## Artifacts

- `AI_Vault/experiments/bench-external/EX-043_macondo_prefix_20261711_10games.json`
- `AI_Vault/experiments/EX-043_macondo_cgp_protocol_results.md`

## Gate

`python -m pytest --tb=line --override-ini addopts= -q` → **259 passed**, 2 skipped (after bridge test).

## SC-2

**Not met** vs Macondo HASTY on enable1. Fair CGP does not flip prefix sign vs EX-042.

## Next

- Quackle pin `35e11bb21a3b` needs new `EX-###` + ENABLE-fair lexicon (blocker).
- Or engine/Macondo-bot change under new prereg (not HY-001 / EX-036 max_equity).

## LOOP

`LOOP|initiative=P2-oss|iteration=compat+prefix|gate=PASS|open_tasks=2|last_slice=EX-043-prefix-REJECT`

`LOOP|status=HALTED|reason=sc2_not_met_macondo_ex043;quackle_not_started_lexicon_tbd`

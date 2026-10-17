# Session 41 — EX-042 prefix vs Macondo

- **Git:** `4ee5c1e`, dirty
- **LOOP:** `iteration=2|gate=PASS|open_tasks=P2-4-deferred|prefix=REJECT`

## Unblock executed

- Macondo **v0.13.8** → `C:\GitHub\scrabble\.tools\macondo-v0.13.8\macondo.exe`
- ENABLE1.kwg via wolges `buildlex` from `lexicons/enable1.txt`
- CGP bridge: `scrabble_engine/macondo_{cgp,client,move,match}.py`, `scripts/ex042_macondo_panel.py`

## Evidence

- Pilot 1 game seed `20261681`: spread **+64**
- Prefix 10 games: W–D–L **6–0–4**, mean spread **−3.6**, CI **−61.2 to +54.0**, wall **242.8 s**
- Kill rule → main 10 **not** run
- Artifact: `bench-external/EX-042_macondo_prefix_20261681_10games.json`

## Tests

- `pytest` **257 passed**, 2 skipped

## SC-2

**Not met** (prefix REJECT).

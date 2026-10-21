# EX-170 — union court + **trials=6** vs `macondo-simming`

**Artifact:** `bench-external/EX-170_scrun_20263281_4games.json`

**Ops:** `MACONDO_CGP_BOT_TIMEOUT_SIM=900`; `SCRABBLE_ENGINE=rust` via project `.venv` (stale site-packages `scrabble_native` missing `solve_exact_endgame` — rebuilt with `python -m maturin develop --release`).

## SC-RUN (4g)

| Mean spread | 95% CI | Crushed gate |
| --- | --- | --- |
| **−66.3** | **−153.6** to **+21.1** | **crushed** (mean ≤ −40) |

## Prefix (10g)

**STOP** — formal 10g not run per prereg.

Trials=6 underperformed trials=8 (**EX-166** **−11.9** ambiguous); not a ladder candidate.

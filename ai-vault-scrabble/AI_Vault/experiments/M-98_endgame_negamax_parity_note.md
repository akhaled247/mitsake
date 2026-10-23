# M-98 — NWL23 simming endgame path vs our `solve_exact`

**Session I** — measure-only note; no engine default changes.

## Macondo simming (opponent)

- **`macondo-simming`** / **`macondo-simming-infer`:** CGP bot path uses Macondo elite simming + optional **negamax endgame** when plies ≥ 2 (`eliteBestPlay`).
- **Harness constraint (`D-NWL23-SIM-1PLY-EG`):** when unseen tiles imply **&lt; 2 plies** of endgame depth, `effective_cgp_bot_code` maps to **`SIMMING_BOT_NO_EG`** (static equity best) — mirrors Macondo helper errors on shallow endgames.
- **NWL23 alphabet:** at `bag=0`, full simming EG may still error on ENABLE1 naming; harness falls back to NO_EG when the terminal skill is unavailable (`D-S4-SIMMING-DATA`).

## Our champion search path

- **`SearchAgent`** with default **`exact_endgame=True`:** when `public_view_exact_eligible(view)`, root move comes from **`solve_exact`** (Python) or **`native_solve_exact`** when `SCRABBLE_ENGINE=rust` — **not** Macondo negamax.
- **Parity tests** disable exact endgame on fixtures to isolate rollout behavior, e.g. `tests/test_rust_depth2_parity.py` (`exact_endgame=False`).

## Smoke / artifact cites

| Check | Command / artifact |
| --- | --- |
| Equity-gap gate smoke (EG off) | `python -m pytest tests/test_depth2_equity_gate.py -q` → **2 passed** (session F) |
| Rust depth-2 fixture | `tests/test_rust_depth2_parity.py` — `exact_endgame=False`, `ENDGAME_DOUBLE` |
| Harness 1-ply EG rule | `ai-vault-scrabble/AI_Vault/DECISION_LOG.md` **D-NWL23-SIM-1PLY-EG** |

## Read for strength panels

Asymmetric hierarchy: opponent may run Macondo negamax in late game while we run exact solver on eligible public views — both are “strong endgame modules,” but **not the same algorithm or information model**. Compare panels on **spread + diagnostics**, not move-by-move EG parity, unless a dedicated CGP endgame audit is preregistered.

# Session 38 — EX-036 prefix

- **Git:** `4ee5c1e`, dirty tree (web + vault + `CONSTRAINTS.md` + `ex036_reply_model.py`)
- **LOOP:** `iteration=1|gate=PASS|open_tasks=P1-next-hypothesis`

## Done

- Repo `CONSTRAINTS.md` (strength floor + pytest gate).
- `scripts/ex036_reply_model.py` + `tests/test_ex036_reply_model.py`.
- EX-036 prefix run (`SCRABBLE_NATIVE=1`): paired Δspread **−25.8**, gate **fail**.

## Artifacts

- `AI_Vault/experiments/EX-036_reply_model_prefix_20261641_10games.json`
- `AI_Vault/experiments/EX-036_reply_model_results.md`
- **D-036** in `DECISION_LOG.md`

## Tests

- `python -m pytest tests/test_ex036_reply_model.py -q` — green after fix.
- Full suite: run at session end.

## Next

- Preregister **EX-037** (single lane): e.g. `equity_minus_reply_score` rollout on `20261651+` with prefix gate vs champion control—not `max_equity` reply.
- Optional: 40-game **control-only** panel on `20261641` to test SC-1 variance (not yet preregistered).

# EX-036 — Reply model prefix results

**Status:** **REJECT** (prefix gate failed). No main sample. No default change.

## Command

```text
cd ai-vault-scrabble
set SCRABBLE_NATIVE=1
python scripts/ex036_reply_model.py --stage prefix
```

Combined wall: **514.7 s**. Backend: native. Git: `4ee5c1e`.

## Arms (both search vs heuristic)

| Arm | `reply_eval` | W–D–L | Mean spread (search as A) | Wall (s) |
| --- | --- | --- | --- | --- |
| Control (champion) | `max_score` | 5–0–5 | **+23.8** | 125.3 |
| Treatment | `max_equity` | 5–0–5 | **−2.0** | 387.1 |

Seeds: `20261641` … `20261650` (`base_seed=20261641`, 10 games).

## Paired comparison (treatment − control)

| Metric | Value |
| --- | --- |
| Mean Δspread | **−25.8** |
| 95% CI | −66.0 to +14.4 |
| Prefix gate (≥ +5.0) | **FAIL** |

## Artifact

`AI_Vault/experiments/EX-036_reply_model_prefix_20261641_10games.json`

## Interpretation

- **HY-036 refuted** on this panel: `max_equity` reply is worse than champion `max_score` for search-vs-heuristic spread, with large paired harm and ~3× rollout wall time on treatment.
- **Incidental (not SC-1):** champion control **leads** heuristic on this 10-game block (+23.8 spread) while P0 baseline on `20261601` was −49.25 over 40 games — high seed variance; do not promote from prefix alone.
- **Next lane (vault-aligned):** do not adopt `max_equity`; do not add ad-hoc decision rules. Preregister a new `EX-###` for the next single intervention (e.g. rollout utility revisit with held-out seeds, or candidate budget with runtime gate). Mechanism: EX-034/EX-021 — overrides hurt; heuristic remains in top-6; fix trial **value**, not reply equity model.

## Decision

Keep champion `reply_eval=max_score`. Register **D-036** in `DECISION_LOG.md`.

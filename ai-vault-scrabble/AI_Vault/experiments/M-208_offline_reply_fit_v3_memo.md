# M-208 — Offline reply fit v3 (reply-ply metric)

**Train JSONL:** `traces/M-207-train.jsonl` (`harvest_id=M-207-train`, 44 `macondo_reply` rows on seeds `20263571`–`20263574`)  
**Timeline:** `traces/M-146-ex196-batch.jsonl` (public-view match, then Macondo replay fallback per seed)  
**Held-out:** `traces/M-198-late-batch.jsonl` seed **`20263575`** (metric only; no weight re-tune)

**Command:**

```text
cd ai-vault-scrabble
.\.venv\Scripts\python.exe scripts/m140_offline_reply_fit.py --jsonl AI_Vault/experiments/traces/M-207-train.jsonl --v3-reply
.\.venv\Scripts\python.exe -m pytest tests/test_calibration_reply.py -q
```

**Implementation:** `scrabble_engine/calibration_reply.py` — reply ply compares `max_score` / `max_equity` opponent reply notation (fixed trial rack `mix_seed(seed, turn_index, 0)`) to `macondo_reply.notation`. Weight grid proxy per `IMPL-S-SEARCH-CORE-REPLY-CAL-phase4.md`.

## Train metrics

Artifact: [`M-208_fit_summary.json`](M-208_fit_summary.json)

| Metric | Value |
| --- | ---: |
| Labeled rows in JSONL | 44 |
| Replayable for reply-ply metric | **22** (`skipped_replay_rows=22` — harvest path drift vs fresh Macondo replay) |
| `rollout_max_score_reply_match_rate` | **0.0** (SC-C; below 15% GO bar) |
| `rollout_max_equity_reply_match_rate` | **0.0455** |
| `chosen_equals_reply_rate` | **0.0** (debug; not SC-C) |

## Proposed **one** knob for **EX-204**

| Knob | Value | Rationale |
| --- | ---: | --- |
| `search_depth2_macondo_reply_weight` | **1.0** | Train grid proxy argmax (`w=1.0` → 4.55% proxy match); tie-break smaller `w` N/A |

**Guard:** No `20263671+` seeds in fit (`FORBIDDEN_FIT_SEEDS` in `calibration_reply.py`).

## Held-out `20263575`

| Metric | Value |
| --- | ---: |
| Rows replayed | 4 |
| `held_out_rollout_max_score_reply_match_rate` | **0.0** |
| `held_out_rollout_max_equity_reply_match_rate` | **0.0** |

**Next:** M-209 GO/NO-GO vs **15%** train bar or fixture parity (M-211).

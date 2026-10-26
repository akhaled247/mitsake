# Implementation spec: Phase 4 — S-SEARCH-CORE-REPLY-CAL

**Parent:** [`SPEC-search-core-reply-calibration.md`](SPEC-search-core-reply-calibration.md) (approved)  
**Plan:** [`tasks/plan.md`](../../tasks/plan.md) § S-SEARCH-CORE-REPLY-CAL  
**Charter:** [`M-205_search_core_reply_cal_charter.md`](../../ai-vault-scrabble/AI_Vault/experiments/M-205_search_core_reply_cal_charter.md)

Phase 4 is **incremental implementation** (TDD slices M-206 → M-215). Each slice ends with verify commands and vault memo before the next.

---

## Cross-cutting design

### Online reply knob (M-210 / EX-204)

**Name:** `search_depth2_macondo_reply_weight` (`float`, default **0.0**).

**Semantics (live search, no CGP oracle):**

| `w` | Opponent reply in depth-2 rollouts |
| --- | --- |
| `0.0` | **`max_score`** only (EX-182) |
| `w ∈ (0,1]` | Per trial, draw `u ~ Uniform(0,1)`; if `u < w` use **`max_equity`** reply else **`max_score`** reply (same sampled rack) |

Rationale: Macondo simming replies are equity-class; v2b labels compare poorly to `max_score` (M-201). Blending toward `max_equity` is the narrow, rust-bounded lever (not full `level5_mix`, M-173 **NO-GO**).

**Fixture parity (M-211):** On frozen JSONL rows, Python **stub** at `w=1.0` forces opponent reply notation = `macondo_reply.notation` (test harness only). Rust hook at `w=1.0` on those fixtures must match stub depth-2 **root move** within documented tolerance (M-194).

**Wire surfaces:**

- `SearchAgent(..., depth2_macondo_reply_weight=0.0)` in `agents.py`
- `scrabble_native` depth-2 path: read weight; when `0.0`, branch identical to today
- `ex043_macondo_panel.py` / `macondo_match.py` / `ex182_search_agent()` kwargs
- `COURT` echo in harvest JSONL when non-zero

**Out of scope:** Oracle injection during EX-204 panel; leave-weight; margin; trial rebalance.

### Reply calibration metric (M-208)

**Train metric:** `rollout_max_score_reply_match_rate` — fraction of rows where, after replaying to the harvested decision and applying `chosen`, the **greedy max_score** opponent reply notation equals `macondo_reply.notation`.

**Implementation:** `scrabble_engine/calibration_reply.py` (new):

- `replay_to_harvest_row(game, row) -> PublicView` after our move
- `opponent_max_score_reply_notation(view, sampled_rack) -> str | None`

Fit script calls this on train JSONL; held-out `20263575` rows only for reporting.

**Weight proposal (M-208):** Grid `w ∈ {0.0, 0.15, 0.25, 0.35, 0.5, 0.65, 1.0}` on **train** rows using **stub** `w` (max_equity vs max_score mixture) to maximize proxy match to `macondo_reply` **without** peeking at `20263671+`. Pick argmax `w`; tie-break toward smaller `w`.

---

## Slice M-206 — Search-isolated replay

### Objective

Dual-run stability on **search-seat move list** only; Macondo opponent may differ on spread/turn count.

### Code

`scripts/determinism_replay_smoke.py`:

| Change | Detail |
| --- | --- |
| `--search-isolated` | `pass := search_moves_match`; set `mode: "search_isolated"` |
| `harness_version` | **3** when `--search-isolated`, else **2** |
| Report fields | `search_moves_stable`, `full_game_pass` (= legacy pass), `opponent_variance_quarantined: true` |

### Contract memo

`AI_Vault/experiments/M-210_search_isolated_replay_contract.md` — cites M-147, owner decision, pass criteria, pins.

Update `M-147_determinism_replay_contract.md` § Search-isolated.

### Verify

```text
cd ai-vault-scrabble
.\.venv\Scripts\python.exe scripts/determinism_replay_smoke.py --seed 20263571 --game-index 0 --search-isolated
```

**Accept:** exit **0** iff `search_moves_stable`; document in `M-206_search_isolated_harness_results.md` if still unstable.

### Tests

`tests/test_determinism_search_isolated.py` — mock or tiny seed: flag toggles `pass` without requiring Macondo if subprocess missing (skip).

---

## Slice M-207 — Train v2b harvest

### Objective

≥ **40** JSONL rows with `macondo_reply` on train seeds `20263571`–`20263574`.

### Command (frozen in results md)

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
.\.venv\Scripts\python.exe scripts/m99_trace_harvest.py ^
  --schema-v2b --harvest-id M-207-train ^
  --panel-json AI_Vault/experiments/bench-external/EX-196_confirm_20263571_10games.json ^
  --max-loss-games 4 --max-positions-per-game 12 --overwrite
```

Filter written rows to seeds `20263571`–`20263574` only (drop others if panel includes `20263575+`).

### Optional extension

If row count < 40: add `--seeds 20263571,20263572,...` to harvest (implement only if needed).

### Verify

`M-207_train_harvest_results.md` with row counts per seed.

---

## Slice M-208 — Reply metric + fit

### Files

- `scrabble_engine/calibration_reply.py` (new)
- `scripts/m140_offline_reply_fit.py` — `--v3-reply`, `--held-out-jsonl`
- `M-208_offline_reply_fit_v3_memo.md`

### Verify

```text
.\.venv\Scripts\python.exe scripts/m140_offline_reply_fit.py --jsonl AI_Vault/experiments/traces/M-207-train.jsonl --v3-reply
.\.venv\Scripts\python.exe -m pytest tests/test_calibration_reply.py -q
```

---

## Slice M-209 — GO/NO-GO

Memo `M-209_reply_hook_go_no_go.md`:

- **GO** if train `rollout_max_score_reply_match_rate` ≥ **0.15** OR M-211 fixture parity ≥ **80%** at `w=1.0` (can run fixture check early on M-198 JSONL).

---

## Slice M-210 — Rust + Python hook

### Touch budget (M-192)

- Rust: one helper + call site in depth-2 reply selection (`search.rs`)
- Python: `SearchAgent`, native bridge kwargs, `ex182_search_agent` unchanged default

### Verify

Knob-off pytest parity with existing depth-2 tests; `test_m194_narrow_reply_parity.py` (M-211).

---

## Slice M-211 — Parity tests

Fixtures: ≥2 lines from `traces/M-198-late-batch.jsonl` or M-207 train (frozen in test data).

---

## Slice M-212 — Prereg EX-204

File: `EX-204_nwl23_macondo_reply_weight_scrun_preregistration.md`

Court: EX-182 + `search_depth2_macondo_reply_weight=<M-208>`; explicit `search_leave_weighted_rack_sample=0`.

Command template mirrors EX-182 with one extra flag on `ex043_macondo_panel.py` (add CLI in M-210).

---

## Slice M-213 — EX-204 SC-RUN

5g `20263671`–`20263675`; `EX-204_scrun_results.md` with **mean spread (95% CI)**.

Wall time: plan ~10+ min/game; set `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`.

---

## Slice M-214 — Hasty guardrail (optional)

Prereg `M-214_hasty_cgp_guardrail_preregistration.md`; 5g `20263676`–`20263680` **only if** not used by EX-204 confirm — if EX-204 confirm not run, use separate seed block or skip with note in M-215.

**Default:** skip if time-constrained; document in synthesis.

---

## Slice M-215 — Synthesis

`M-215_search_core_reply_cal_synthesis.md`, checkpoint, `AGENT_CURRENT.md`, full pytest.

---

## Implementation order (checkpoints)

```text
M-206 (harness) → M-207 (data) → M-208 (metric) → M-209 (gate)
    → [GO] M-210 → M-211 → M-212 → M-213 → [opt M-214] → M-215
    → [HALT] M-215 with science-only exit
```

---

## Code style reference

```python
# agents.py — trial reply branch (conceptual)
if depth2_macondo_reply_weight > 0.0 and rng.random() < depth2_macondo_reply_weight:
    reply_move = best_equity_reply(...)
else:
    reply_move = best_max_score_reply(...)
```

```rust
// search.rs — w=0.0 must compile to existing max_score path
let use_equity = w > 0.0 && trial_rng.next_f64() < w;
```

---

## Boundaries (Phase 4)

- **Always:** one knob on EX-204; prereg before JSON.
- **Never:** tune weight using `20263671+` outcomes; promote from 5g alone.

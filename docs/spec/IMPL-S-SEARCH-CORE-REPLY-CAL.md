# Implementation spec: Phase 4 — `S-SEARCH-CORE-REPLY-CAL`

**Parent spec:** [`SPEC-search-core-reply-calibration.md`](SPEC-search-core-reply-calibration.md) (approved)  
**Plan / tasks:** [`tasks/plan.md`](../../tasks/plan.md) § `S-SEARCH-CORE-REPLY-CAL`, [`tasks/todo.md`](../../tasks/todo.md) **M-206**–**M-215**  
**Charter:** [`M-205_search_core_reply_cal_charter.md`](../../ai-vault-scrabble/AI_Vault/experiments/M-205_search_core_reply_cal_charter.md)

This document is the **Phase 4 (Implement)** contract: what to build, where, and how to verify each task. One task per session slice unless noted.

---

## Global invariants

| Rule | Detail |
| --- | --- |
| Court baseline | EX-182: rust depth-2, k=12, trials=8, ms=1200, `equity_score_union`, `reply_eval=max_score`, `legacy` utility |
| EX-204 | EX-182 + **only** `search_depth2_macondo_reply_weight`; leave-weight **0** |
| Knob off | `search_depth2_macondo_reply_weight=0.0` must match current EX-182 rust path (bit-for-bit move on parity fixtures) |
| Research | No bench JSON before prereg md; no tuning on `20263671+` during M-208 fit |
| Gate | `cd ai-vault-scrabble && .\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q` after every code slice |

---

## Reply hook semantics (M-210 — locked for implementers)

**Problem:** Rollouts use `max_score` opponent reply; Macondo simming does not. We cannot inject `macondo_reply` during live ladder games.

**Online behavior (`w = search_depth2_macondo_reply_weight`, `0 ≤ w ≤ 1`):**

At the **depth-2 opponent reply ply** inside each trial, compute two legal replies on the sampled opponent rack:

1. **Greedy score** — same as today (`max_score` / `generate_plays_max_score`).
2. **Greedy equity** — best equity play (`max_equity` path in Python; mirror in rust).

**Blend utility** at the reply ply (legacy spread term):

```text
U_reply = (1 - w) * U_max_score + w * U_max_equity
```

where each `U_*` is the existing legacy continuation value after playing that reply (counter-move + leave unchanged from current depth-2).  
`w=0` → EX-182; `w=1` → pure max_equity reply ply (still not `level5_mix`).

**Fixture / parity mode (tests only):** When `SearchAgent` is constructed with `reply_fixture_macondo: dict | None` (test-only kwarg, **not** in `ex043` kwargs), at `w=1` the reply ply plays the recorded `macondo_reply` placement from JSONL (notation → move). M-211 compares rust vs Python on ≥2 frozen rows.

**Rust surface:** one hook in `scrabble_native/src/search.rs` in the depth-2 reply evaluation path; expose `depth2_macondo_reply_weight: f64` on `search_choose` / Python `SearchAgent` mirror. No trial-major RNG changes when `w=0`.

**Out of scope:** `level5_mix`, top-3 equity mixture, per-trial Macondo CGP subprocess.

---

## M-206 — Search-isolated replay

### Objective

Prove **search-seat move lists** are stable across dual full-game replay when Macondo opponent stochasticity causes spread divergence (M-147 **FAIL**).

### Design

1. Add CLI flag `--search-isolated` to `determinism_replay_smoke.py`.
2. When set:
   - `pass := run_a.search_moves == run_b.search_moves` (ignore `spread_search`).
   - Report fields: `mode: "search_isolated"`, `search_moves_stable`, `spread_match` (informational).
   - `harness_version`: **3** (bump from 2).
3. Optional: `--search-only-json` artifact with move list only (for harvest pinning).

### Files

| File | Change |
| --- | --- |
| `scripts/determinism_replay_smoke.py` | Flag + pass logic |
| `AI_Vault/experiments/M-210_search_isolated_replay_contract.md` | **Create** — pins, pass criteria, relation to M-147 |
| `AI_Vault/experiments/M-147_determinism_replay_contract.md` | § Search-isolated cross-link |

### Verify

```text
cd ai-vault-scrabble
.\.venv\Scripts\python.exe scripts/determinism_replay_smoke.py --seed 20263571 --game-index 0 --search-isolated
```

**Accept:** exit **0** and `search_moves_stable: true` **or** memo documents instability with owner pins and harvest may proceed anyway (owner already accepted search-isolated for calibration).

### Tests

Add `tests/test_determinism_search_isolated.py` — mock or minimal dual-run if Macondo missing; else `@pytest.mark.macondo` skip.

---

## M-207 — Train v2b harvest

### Objective

≥ **40** JSONL rows with non-null `macondo_reply` on **train** seeds only.

### Design

**Panel source:** `AI_Vault/experiments/bench-external/EX-196_confirm_20263571_10games.json` (contains seeds `20263571`–`20263580`).

**Harvest command (baseline):**

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
.\.venv\Scripts\python.exe scripts/m99_trace_harvest.py ^
  --schema-v2b ^
  --panel-json AI_Vault/experiments/bench-external/EX-196_confirm_20263571_10games.json ^
  --harvest-id M-207-train ^
  --max-loss-games 4 ^
  --max-positions-per-game 12 ^
  --overwrite
```

**Seed filter (implement if missing):** Add `--include-seeds 20263571,20263572,20263573,20263574` to skip `20263575` (held-out) and `20263576+` when panel lists more games. If not implemented in M-207 slice, post-filter JSONL in M-208 script.

**Do not** harvest from `20263671+`.

### Files

| File | Change |
| --- | --- |
| `scripts/m99_trace_harvest.py` | Optional `--include-seeds` / `--exclude-seeds` |
| `AI_Vault/experiments/traces/M-207-train.jsonl` | Output |
| `AI_Vault/experiments/M-207_train_harvest_results.md` | Row counts per seed |

### Verify

Row count script:

```text
.\.venv\Scripts\python.exe -c "import json; from pathlib import Path; p=Path('AI_Vault/experiments/traces/M-207-train.jsonl'); rows=[json.loads(l) for l in p.read_text().splitlines() if l.strip()]; mr=sum(1 for r in rows if r.get('macondo_reply')); print(len(rows), mr)"
```

**Accept:** `mr >= 40` and all seeds ∈ {20263571..20263574}.

---

## M-208 — Reply-ply metric + offline fit

### Objective

Train **rollout reply match rate** and propose **one** `w` for EX-204.

### Design

1. **Replay helper** `scrabble_engine/reply_calibration.py` (new, small):
   - Input: one v2b row + `seed`, `game_index`, `turn_index`, `chosen`.
   - Replay game to search decision, apply `chosen`, sample opponent rack with **fixed trial seed** `(seed, turn_index, 0)`.
   - Return `max_score` reply **notation** on that rack (Python `SearchAgent` internals or `generate_plays` + greedy score).

2. **Extend** `scripts/m140_offline_reply_fit.py`:
   - CLI: `--jsonl`, `--held-out-jsonl` (optional, seed 20263575 only).
   - Metrics:
     - `rollout_max_score_reply_match_rate` (train): `predicted_notation == macondo_reply.notation`.
     - Deprecate misleading `macondo_reply_notation_match_rate` (chosen vs reply) — keep key as `chosen_equals_reply_rate` for debug only.
   - **Fit `w`:** grid `w ∈ {0, 0.1, …, 1.0}` using **blended reply notation** heuristic: at each w, use max_score if `w<0.5` else max_equity (coarse) **or** simulate blend pick by comparing which reply notation matches Macondo more often on train — document exact rule in memo.
   - **Simpler approved v1:** propose `w` = argmax over grid of **expected** match rate using max_equity-only at w≥0.5 and max_score at w<0.5; pick w with highest train match; validate on held-out `20263575` rows only (no re-tune).

3. Output memo `M-208_offline_reply_fit_v3_memo.md` with proposed `search_depth2_macondo_reply_weight`.

### Files

| File | Change |
| --- | --- |
| `scrabble_engine/reply_calibration.py` | New |
| `scripts/m140_offline_reply_fit.py` | v3 metrics + knob proposal |
| `tests/test_reply_calibration.py` | ≥1 row from M-198 JSONL fixture |
| `AI_Vault/experiments/M-208_offline_reply_fit_v3_memo.md` | Results |

### Verify

```text
.\.venv\Scripts\python.exe scripts/m140_offline_reply_fit.py --jsonl AI_Vault/experiments/traces/M-207-train.jsonl
```

**Accept:** memo cites train match rate, held-out check on 20263575, single proposed `w`.

---

## M-209 — GO/NO-GO

### Objective

Gate Track C.

### Design

Vault memo only.

**GO if:**

- Train `rollout_max_score_reply_match_rate` ≥ **0.15** at baseline w=0 **or** after proposed w from M-208, **or**
- M-211 fixture parity ≥ **80%** at w=1.0 on ≥2 frozen rows (can run early parity spike before full M-210).

**HALT:** skip M-210–M-213; M-215 synthesis documents HALT.

### File

`AI_Vault/experiments/M-209_reply_hook_go_no_go.md`

---

## M-210 — Narrow rust reply hook

### Objective

Ship `search_depth2_macondo_reply_weight` per **Reply hook semantics** above.

### Design

| Layer | Work |
| --- | --- |
| `scrabble_native/src/search.rs` | Depth-2 reply: compute score- and equity-best reply; blend with `w` |
| `scrabble_native/src/lib.rs` / PyO3 | Pass `depth2_macondo_reply_weight: f64` |
| `scrabble_engine/agents.py` | Kwarg + rust bridge; test-only `reply_fixture_macondo` |
| `scrabble_engine/macondo_match.py` | `search_depth2_macondo_reply_weight` for `ex043` |
| `scripts/ex043_macondo_panel.py` | `--search-depth2-macondo-reply-weight` |
| `scripts/run_bench_external.py` | Echo in panel JSON metadata |

**Parity:** `w=0` rust vs python on existing depth-2 parity tests.

### Verify

```text
cd ai-vault-scrabble\scrabble_native && ..\.venv\Scripts\maturin develop --release
cd ..
$env:SCRABBLE_ENGINE='rust'
.\.venv\Scripts\python.exe -m pytest tests/ -k "depth2 or search" -q
```

---

## M-211 — Parity tests

### Objective

`tests/test_m194_narrow_reply_parity.py` per M-192.

### Design

- Load ≥2 lines from `AI_Vault/experiments/traces/M-198-late-batch.jsonl` (or M-207) as fixtures.
- Python: `SearchAgent(..., depth2_macondo_reply_weight=1.0, reply_fixture_macondo=row["macondo_reply"])`.
- Rust: same kwargs via bridge.
- Assert chosen root move notation matches between backends **or** reply-ply notation matches at fixture step (document tolerance in `M-211_narrow_reply_parity_results.md`).

### Verify

```text
.\.venv\Scripts\python.exe -m pytest tests/test_m194_narrow_reply_parity.py -q
```

---

## M-212 — Prereg EX-204

### Objective

`EX-204_nwl23_macondo_reply_weight_scrun_preregistration.md` before JSON.

### Content checklist

| Field | Value |
| --- | --- |
| Opponent | `macondo-simming` |
| Engine | `SCRABBLE_ENGINE=rust` |
| Court | EX-182 table from [`EX-182_rust_union_cand12_preregistration.md`](../../ai-vault-scrabble/AI_Vault/experiments/EX-182_rust_union_cand12_preregistration.md) |
| **One knob** | `search_depth2_macondo_reply_weight=<from M-208>` |
| **Explicit off** | `search_leave_weighted_rack_sample=0` |
| Seeds | `20263671`–`20263675` (5g) |
| Confirm rule | 10g `20263671`–`20263680` if SC-RUN mean **> −40** |
| Full `ex043` command block | Copy EX-182 + new flag |

---

## M-213 — EX-204 SC-RUN 5g

### Objective

Strength artifact + results md.

### Command template

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py ^
  --experiment-id EX-204-SCRUN ^
  --base-seed 20263671 ^
  --games 5 ^
  --macondo-opponent macondo-simming ^
  --search-rollout-depth 2 ^
  --search-rollout-depth-ms-cap 1200 ^
  --search-candidates 12 ^
  --search-trials 8 ^
  --search-candidate-pool equity_score_union ^
  --search-depth2-macondo-reply-weight <W> ^
  --json-out AI_Vault/experiments/bench-external/EX-204_scrun_20263671_5games.json ^
  --overwrite
```

### Outputs

- `bench-external/EX-204_scrun_20263671_5games.json`
- `EX-204_scrun_results.md` — **mean spread (95% CI)**, cap-hit, compare to EX-200 5g **−5.0**

**Wall time:** ~100s/game class; plan **5g** only unless confirm gate met.

---

## M-214 — Hasty guardrail (optional)

### Objective

No regression vs weaker opponent.

### Design

Prereg `M-214_hasty_cgp_guardrail_preregistration.md`; 5g on **EX-182** (w=0), seeds `20263686`–`20263690` **only if** registering new block — **or** reuse `20263651` pattern with note “repeat guardrail post EX-204” in synthesis.

**Default for implementer:** skip if time-constrained; document skip in M-215.

---

## M-215 — Phase synthesis

### Objective

Close LOOP; update routing.

### Deliverables

| Artifact | Content |
| --- | --- |
| `M-215_search_core_reply_cal_synthesis.md` | Tracks A–C, EX-204 or HALT, rung 13 **BLOCKED** unless `significant_win` |
| `session_checkpoints/2026-10-25-session*-m215-reply-cal-exit.md` | Handoff |
| `AGENT_CURRENT.md` | `phase=DONE` or next owner pick |
| `tasks/todo.md` | All checkboxes; LOOP **DONE** |

---

## Dependency diagram (implement order)

```mermaid
flowchart TD
  M205[M-205 done]
  M206[M-206 harness]
  M207[M-207 harvest]
  M208[M-208 fit]
  M209[M-209 GO/NO-GO]
  M210[M-210 rust hook]
  M211[M-211 parity]
  M212[M-212 prereg]
  M213[M-213 EX-204]
  M214[M-214 guardrail opt]
  M215[M-215 synthesis]
  M205 --> M206 --> M207 --> M208 --> M209
  M209 -->|GO| M210 --> M211 --> M212 --> M213 --> M214 --> M215
  M209 -->|HALT| M215
```

---

## Open implementation notes (non-blocking)

1. **Seed filter in harvest** — prefer `--include-seeds` in M-207 to avoid manual JSONL filtering.
2. **Held-out 20263575** — never merge into train JSONL for fit grid.
3. **Confirm 10g** — owner/agent only if M-213 SC-RUN mean **> −40**; separate prereg file `EX-204_confirm10_...`.
4. **Ops dashboard** — optional link to this IMPL spec in a later slice; not required for M-215.

---

## Spec approval chain

| Phase | Artifact | Status |
| --- | --- | --- |
| 1 Specify | `SPEC-search-core-reply-calibration.md` | Approved |
| 2 Plan | `tasks/plan.md` | Active |
| 3 Tasks | `tasks/todo.md` M-206–M-215 | Open |
| 4 Implement | **This file** | Ready — start **M-206** |

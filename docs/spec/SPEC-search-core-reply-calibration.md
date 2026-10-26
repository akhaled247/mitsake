# Spec: search-core calibrated reply (rung 13 follow-on)

**Status:** Approved v1 (2026-10-25) — owner resolved open questions; Plan/Tasks in `tasks/plan.md` § `S-SEARCH-CORE-REPLY-CAL`  
**Parent initiative:** [`SPEC-mitsake-ladder-supremacy.md`](SPEC-mitsake-ladder-supremacy.md)  
**Capability map modules:** `observability` → `calibration-pipeline` → `search-core`  
**Proposed LOOP id:** `S-SEARCH-CORE-REPLY-CAL`  
**Prior exit:** [`M-204_rung13_simming_close_synthesis.md`](../../ai-vault-scrabble/AI_Vault/experiments/M-204_rung13_simming_close_synthesis.md)

## Assumptions (correct before Plan)

1. **North star unchanged:** Clear rung 13 vs `macondo-simming` on **rust EX-182-class** court (**1200 ms**, frozen kwargs) with preregistered panels — not a full Macondo simming clone inside mitsake.
2. **Lead court:** **EX-182** remains the promotion baseline; strength EX packages add **one** `search_*` knob per `EX-###`.
3. **EX-204 is in play:** Owner **reopens** M-193 **HALT** for this phase only, bounded by [`M-192_narrow_rust_reply_charter.md`](../../ai-vault-scrabble/AI_Vault/experiments/M-192_narrow_rust_reply_charter.md) — still **no** full `level5_mix` port (M-173 class remains out unless a later owner decision).
4. **Determinism:** **Search-isolated replay** is acceptable for calibration (owner 2026-10-25); full dual Macondo **PASS** is not a phase gate. Document mode + pins in **M-206** / **M-210** memo.
5. **Seeds:** Strength panel uses reserved **EX-204** block **`20263671`–`20263675`** (5g); confirm **`20263671`–`20263680`** if SC-RUN mean **> −40**. No **EX-205** block (EX-204 subsumes narrow reply SC-RUN). Calibration harvest on train seeds only; held-out for fit check only.
6. **Clock:** Ladder equity stays **1200 ms** `search_rollout_depth_ms_cap`; no ms-cap ladder promotion in this phase.
7. **M-173 / M-193:** Owner **reopens** narrow rust reply for this phase only ([`M-205_owner_m193_reopen_decision.md`](../../ai-vault-scrabble/AI_Vault/experiments/M-205_owner_m193_reopen_decision.md)); full `level5_mix` remains **NO-GO**.
8. **Belief knobs:** **EX-204** court keeps **`search_leave_weighted_rack_sample` off** (EX-182 baseline) so spread is attributable to reply weight only.

## Objective

Improve **defensive / blocking move choice** against simming by making depth-2 rollouts see **more realistic opponent replies**, without reimplementing Macondo’s full nested MC stack.

**User / consumer:** Research agent and owner running NWL23 ladder panels.

**Problem statement (evidence):**

- Mitsake champion search is **equity shortlist + shallow depth-2** with **`max_score`** reply in EX-182 rollouts.
- v2b smoke fit: **0%** useful reply alignment vs Macondo CGP on harvested rows ([`M-201_offline_reply_fit_v2_memo.md`](../../ai-vault-scrabble/AI_Vault/experiments/M-201_offline_reply_fit_v2_memo.md)); leave-weight alone (**EX-200**/**EX-203**) did not clear rung 13 ([`M-204_rung13_simming_close_synthesis.md`](../../ai-vault-scrabble/AI_Vault/experiments/M-204_rung13_simming_close_synthesis.md)).
- Dual replay **FAIL** on `20263571` blocks trustworthy large harvests ([`M-147_determinism_replay_contract.md`](../../ai-vault-scrabble/AI_Vault/experiments/M-147_determinism_replay_contract.md)).

**Out of scope for this spec:**

- Full Macondo-style nested simming; GADDAG default wiring; `search_match_margin_weight` / trial-rebalance / PV-first promotion; rungs 14–18; champion default change without ladder gate.

## Tech stack

- Python 3.x + `pytest` (`ai-vault-scrabble/`)
- Rust `scrabble_native` via `maturin develop` / `SCRABBLE_ENGINE=rust`
- Macondo CGP harness (`scripts/ex043_macondo_panel.py`), opponent `macondo-simming`
- Trace harvest `scripts/m99_trace_harvest.py` (**v2b** schema)
- Offline fit `scripts/m140_offline_reply_fit.py` (extend for reply-centric metrics)

## Commands

From repo root / `ai-vault-scrabble/`:

```text
# Regression gate (every slice)
cd ai-vault-scrabble
.\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q

# Rust extension (when touching search)
cd scrabble_native
maturin develop --release
cd ..
$env:SCRABBLE_ENGINE='rust'

# Determinism smoke (Track A)
.\.venv\Scripts\python.exe scripts/determinism_replay_smoke.py --seed 20263571 --game-index 0

# v2b harvest (Track B) — exact flags fixed in phase charter after seed split approved
.\.venv\Scripts\python.exe scripts/m99_trace_harvest.py --schema-v2b --harvest-id M-210-train --overwrite ...

# Offline reply fit (Track B)
.\.venv\Scripts\python.exe scripts/m140_offline_reply_fit.py --jsonl AI_Vault/experiments/traces/<train>.jsonl

# Strength SC-RUN (Track C) — only after prereg md + GO from M-209
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py --experiment-id EX-204-SCRUN --base-seed 20263671 --games 5 --macondo-opponent macondo-simming ... --json-out AI_Vault/experiments/bench-external/EX-204_scrun_20263671_5games.json --overwrite
```

## Project structure

| Path | Role |
| --- | --- |
| `docs/spec/SPEC-search-core-reply-calibration.md` | This module spec |
| `docs/plan/benchmark-seeds.md` | **EX-204** block `20263671+` (already registered); calibration seed split in M-205 charter |
| `ai-vault-scrabble/scripts/determinism_replay_smoke.py` | Track A harness |
| `ai-vault-scrabble/scripts/m99_trace_harvest.py` | Track B labels (`macondo_reply`) |
| `ai-vault-scrabble/scripts/m140_offline_reply_fit.py` | Track B metrics + one-knob proposal |
| `ai-vault-scrabble/scrabble_native/src/search.rs` (or documented hook) | Track C narrow reply weight |
| `ai-vault-scrabble/tests/test_m194_narrow_reply_parity.py` | Track C parity (create per M-192) |
| `ai-vault-scrabble/AI_Vault/experiments/` | Prereg, results, synthesis memos |
| `tasks/plan.md` / `tasks/todo.md` | Phase 2+ only after spec approval |

## Code style

- One **optional** `search_*` knob per strength experiment; default path must match EX-182 when knob is off.
- Rust/Python parity tests for any reply hook change.
- Panel JSON and vault memos report **mean spread (95% CI)**; never promote on 5g alone.

Example (knob naming per M-192):

```python
# SearchAgent / court kwargs — proposed; exact name locked in EX-205 prereg
search_depth2_macondo_reply_weight: float = 0.0  # 0.0 = EX-182 behavior
```

## Testing strategy

| Level | What |
| --- | --- |
| **Unit / parity** | Narrow reply hook: frozen `PublicView` rows from v2b JSONL; pytest `test_m194_narrow_reply_parity.py` |
| **Harness** | `determinism_replay_smoke.py` → `M-147_determinism_dual_run_stdout.json` with `pass: true` **or** documented fail isolation memo |
| **Calibration** | Held-out reply metric on v2b JSONL (see Success Criteria); no peek at `20263681+` games during fit |
| **Strength** | Prereg **EX-205** SC-RUN **5g** vs `macondo-simming`; confirm **10g** only if SC-RUN mean **> −40** (existing ladder rule) |
| **Guardrail** | Optional **M-214** 5g vs `macondo-hasty-cgp` on EX-182 baseline after Track C |

## Boundaries

**Always:**

- Register seeds before bench JSON; one knob per `EX-###`.
- Pair owner-facing spread claims with **95% CI**.
- Label rust vs Python backend on any panel.

**Ask first:**

- Opening `LOOP|S-SEARCH-CORE-REPLY-CAL` in `tasks/todo.md`.
- Changing EX-182 champion defaults or ms-cap ladder policy.
- Expanding M-192 scope beyond **one** reply mechanism / **one** rust hook surface.
- Owner override text for M-173 / M-193 in vault before EX-204/EX-205.

**Never:**

- Claim rung 13 **CLEARED** without **`significant_win`** confirm.
- Tune on held-out validation seeds (`20263681+` for EX-205).
- Ship full `level5_mix` as default reply in this phase.

## Success criteria

### Phase exit (engineering + science)

| Id | Criterion | Track |
| --- | --- | --- |
| **SC-A** | Vault memo **M-210** documents **search-isolated** replay mode + pins; harness reports search-seat move-list stability across dual run (Macondo opponent variance quarantined). Full-game dual **PASS** is optional, not required | A |
| **SC-B** | v2b JSONL with **≥ 40** train rows with non-null `macondo_reply`, from **≥ 3** distinct EX-196-class simming seeds (not `20263681+`) | B |
| **SC-C** | Offline report defines **rollout reply match rate**: fraction of train rows where depth-2 **`max_score`** (or stub) opponent reply **notation** equals `macondo_reply.notation` on the **reply ply** (fix M-140 conflation of `chosen` vs reply) | B |
| **SC-D** | **M-209 GO/NO-GO:** **GO** only if SC-C **≥ 15%** on train **or** narrow rust hook achieves **≥ 80%** parity on **≥ 2** frozen fixtures at `w=1.0`; else **HALT** Track C and end phase with synthesis | B→C |
| **SC-E** | If **GO:** `search_depth2_macondo_reply_weight` shipped with knob-off parity; **EX-204** prereg + SC-RUN **5g** artifact with mean spread (95% CI) | C |
| **SC-F** | `pytest` gate exit 0 at phase exit | all |

### Ladder (informational — not required to exit phase)

- **EX-204** SC-RUN mean **> EX-200 5g reference (−5.0)** *and* CI still ambiguous is **signal**, not promotion.
- Rung 13 **CLEARED** only via separate confirm panel meeting **`significant_win`** ([`SPEC-mitsake-ladder-supremacy.md`](SPEC-mitsake-ladder-supremacy.md)).

## Serial tracks (build order)

```text
Track A — determinism (observability)
    └─► Track B — v2b harvest + reply metrics (calibration-pipeline)
            └─► Track C — narrow rust reply + EX-205 (search-core)
```

**Strength panel (frozen intent):**

| EX | When | Seeds | Court |
| --- | --- | --- | --- |
| **EX-204** | Track C if M-209 **GO** (M-193 reopened) | `20263671`–`20263675` (5g); confirm `20263671`–`20263680` if mean **> −40** | EX-182 + **one** `search_depth2_macondo_reply_weight` from offline fit; **no** leave-weight |

**Calibration seed split (proposed — owner may edit in Plan):**

| Split | Seeds | Use |
| --- | --- | --- |
| Train harvest | `20263571`, `20263572`, `20263573` (+ optional `20263574`) | JSONL + fit |
| Held-out fit check | `20263575` | Reply metric only; no knob tuning |
| Strength | `20263671+` | **EX-204** only |

## Owner decisions (2026-10-25)

| # | Decision |
| --- | --- |
| 1 | **Search-isolated replay** OK for calibration (SC-A) |
| 2 | **Reopen** M-193 narrow reply; M-173 full `level5_mix` stays **NO-GO** |
| 3 | **GO** bar: **≥ 15%** train reply match **or** fixture parity per SC-D |
| 4 | Use **EX-204** reserved seeds; **no EX-205** |
| 5 | **Leave-weight off** on EX-204 (serial attribution) |

## Phase 4 (implement)

Detailed per-task design, reply-hook semantics, and verify commands: [`IMPL-S-SEARCH-CORE-REPLY-CAL.md`](IMPL-S-SEARCH-CORE-REPLY-CAL.md).

## Phase 4 implementation

Detailed slices (M-206–M-215): [`IMPL-S-SEARCH-CORE-REPLY-CAL-phase4.md`](IMPL-S-SEARCH-CORE-REPLY-CAL-phase4.md).

## Related artifacts

- [`M-192_narrow_rust_reply_charter.md`](../../ai-vault-scrabble/AI_Vault/experiments/M-192_narrow_rust_reply_charter.md)
- [`M-193_rust_reply_halt.md`](../../ai-vault-scrabble/AI_Vault/experiments/M-193_rust_reply_halt.md)
- [`CAPABILITY-MAP-mitsake-ladder-supremacy.md`](CAPABILITY-MAP-mitsake-ladder-supremacy.md) — modules `observability`, `calibration-pipeline`, `search-core`

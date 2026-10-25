# M-131 — Throughput slice C go/no-go (rust depth-2)

**Session:** S-RUNG13-SERIAL-B / M-131 (2026-10-24)  
**Git:** `4818b79` (dirty)  
**Baseline:** `M-130_cap_hit_baseline_pre_slice_c.md` — trace cap-hit **1.00** (24/24), self-play **0.9565** (22/23) @ EX-182 court  
**Prior slices:** M-112 bag scratch + cap-hit fast path; M-113 confirmed fixture wall (−7% to −27%) — **no** second rust change in M-113.

---

## Label

**GO** — implement **one** rust depth-2 lever in **M-132**: **amortize opponent-rack sampling pool build** inside `search_choose_depth2` (cap-path / trial-scheduling hygiene). **NO-GO** on court-knob flips, equity pruning, and GADDAG in this slice.

---

## Candidate levers (M-111 / M-112 scope)

| Lever | Verdict | Rationale |
| --- | --- | --- |
| **Cap-path: reuse unseen→tile pool for `sample_opponent`** | **GO (M-132)** | EX-182 default has `pair_trial_samples=False`; rust loops **trials × candidates** and rebuilds a full bag pool on **every** `sample_opponent` call (`search.rs` ~L39–47). Up to **trials×k = 96** O(bag) expansions/decision before depth-2 work. Hoist one expanded pool per decision (or per trial outer step), keep **independent** `shuffle_strings` + take per call — **no** change to trial-major order or totals semantics vs Python `_evaluate_depth2`. |
| **Trial scheduling: enable `pair_trial_samples` on lead court** | **NO-GO** | Changes cross-candidate opponent draws per trial (supported knob, but **strength** / frozen EX-182 kwargs). Not a rust-only throughput slice. |
| **Safe pruning: skip low-equity candidates before trials** | **NO-GO** | Can change move choice under `equity_score_union`; no preregistered bound. M-111 scoped pruning only if proven safe — not justified at **~100%** cap-hit (need cheaper trials, not fewer candidates). |
| **Cap-path: more `depth2_trial_value` micro-opts** | **DEFER** | Second-order after sampling hoist; revisit in M-133 if cap-hit unchanged. |
| **GADDAG / root gen** | **NO-GO** | M-111 **DEFER**; M-130 still rollout/cap-bound on trace. |

---

## M-132 implementation sketch (GO path)

**Goal:** Cut redundant allocations and unseen walks in the hot loop while preserving depth-2 parity with Python.

| Area | File | Touch |
| --- | --- | --- |
| Pool hoist + `sample_opponent` | `scrabble_native/src/search.rs` | Build `Vec<String>` pool once per decision (or reuse buffer); `sample_opponent` shuffles a **copy** or subslice per call matching current draw semantics. |
| PyO3 surface | `scrabble_native/src/lib.rs` | **No** new kwargs if behavior unchanged. |
| Bridge | `scrabble_engine/native_bridge.py` | **No** change expected (`search_choose_depth2` signature unchanged). |
| Tests | `tests/test_rust_depth2_parity.py`, `tests/test_rust_depth2_telemetry.py` | Re-run full pytest gate after `maturin develop`. |

**Verification (M-133):** Re-run M-130 profiling commands; target plan checkpoint **≥5 pp** trace cap-hit drop **or** **≥10%** fixture wall vs M-130 JSONs.

---

## Risks

| Risk | Mitigation |
| --- | --- |
| RNG / sample parity drift | Existing rust depth-2 parity tests; fixture moves unchanged check on three-position profile. |
| Memory (one large pool per decision) | Bag ≤ 100 tiles; negligible vs rollout cost. |
| Scope creep | **One** hoist only; no `reply_eval`, gap gate, or candidate-count changes. |

---

## Effort

| Work | Estimate |
| --- | --- |
| Rust pool hoist + `maturin develop` | **0.5 session** |
| pytest + M-130-class profile spot-check | **0.5 session** |
| **Total** | **≤1 session** (within plan “halt slice C if >2 sessions”) |

---

## Downstream

| Task | Action |
| --- | --- |
| **M-132** | Implement GO path above |
| **M-133** | Profile delta vs `M-130_profile_*.json` |
| **M-131 no-go paths** | If M-133 fails threshold, document **no-go for EX-196** per plan checkpoint (no ms-cap fishing) |

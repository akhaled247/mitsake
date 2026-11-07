# Spec: mitsake ladder supremacy (“Stockfish of Scrabble”)

**Status:** Owner-amended v1.2 (2026-10-31) — exploration lane broadened; rung 13 **BLOCKED**
**Last phase exit:** `S-TIER-B-POMDP-CORE` (`M-186_tier_b_pomdp_core_synthesis.md`)  
**Intent:** [`docs/intent/scrabble-ai.md`](../intent/scrabble-ai.md)  
**Active ladder plan:** [`tasks/plan.md`](../../tasks/plan.md) (`NWL23-MACONDO-ELITE`)  
**Quality contract:** [`CONSTRAINTS.md`](../../CONSTRAINTS.md)  
**Capability map:** [`CAPABILITY-MAP-mitsake-ladder-supremacy.md`](CAPABILITY-MAP-mitsake-ladder-supremacy.md)

## Assumptions (proceed unless corrected)

1. **North star:** Strongest **open-source** engine on the **Macondo ladder** (simming → elite), fair harness — not “beat humans in six months” without a separate human track.
2. **NWL23** formal lexicon; no importing Quackle/Macondo source into mitsake. Independent implementation of studied mechanisms is allowed.
3. **Rung 13** (`macondo-simming`) remains the critical gate; **M-20+** (rungs 14–18) stays deferred until preregistered **`significant_win`**.
4. Exploration may use Python prototypes or broader Rust courts; formal ladder claims still require a locked Rust implementation on the promotion reference court.
5. New experiments follow the two-lane policy in [`RESEARCH-EXPLORATION-POLICY.md`](RESEARCH-EXPLORATION-POLICY.md). EX-239 remains frozen under its preregistration.

## Objective

Close **rung 13** with **`significant_win`**, then execute **rungs 14–17** and **rung 18 elite**, so mitsake matches the intent doc’s “Stockfish of Scrabble” bar on reproducible panels.

### Initiative success criteria

| Milestone | Criterion | Status |
| --- | --- | --- |
| Rung 13 | **`significant_win`** on confirm vs `macondo-simming` (95% CI lower **> 0**, preregistered court) | ⬜ **BLOCKED** |
| Rungs 14–17 | Each **CLEARED** per `docs/spec/strength-phase-s4-macondo-ladder.md` | ⬜ deferred |
| Rung 18 | Elite panel passed or owner-documented SKIP | ⬜ deferred |
| Engineering | One **rust-eligible** lead court for simming strength claims | ✅ **EX-182** |
| Regression | `.\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q` exit 0 | ✅ (388 pass @ M-186) |

### Completion checklist (engineering delivered)

Use this as the spec-level “done” ledger; strength rows cite vault `EX-###_scrun_results.md` / synthesis memos.

**Tier A (`S-TIER-A-MINOR`, M-153)**

- [x] Turn-level replay + spread timeline (M-145–M-146)
- [x] Determinism / replay contract documented (M-147; dual-run **FAIL** recorded)
- [x] `pair_trial_samples` rust parity (M-151)
- [x] Endgame parity **memo** (M-152)
- [x] Bench velocity go/no-go (M-148)
- [x] M-99 trace v2 harvest (M-149–M-150)

**Tier B — search (`S-TIER-B-SEARCH`, M-169)**

- [x] `search_match_margin_weight` + **EX-198** SC-RUN (spread **falsified**)
- [x] `search_depth2_trial_rebalance_top_k` + **EX-199** SC-RUN (spread **falsified**)
- [x] **M-168** hasty-cgp guardrail post search engineering
- [x] Rust `level5_mix` reply port — **NO-GO** (M-157; unchanged in POMDP-core)

**Tier B — POMDP-core (`S-TIER-B-POMDP-CORE`, M-186)**

- [x] Phase charter + seeds `20263621+` (M-170, `benchmark-seeds.md`)
- [x] GADDAG owner **GO** (M-171)
- [x] GADDAG rust spike + crowded parity test (M-187, `test_gaddag_parity.py`)
- [x] GADDAG profile memo; **default wiring NO-GO** (M-188)
- [x] Explicit belief design (M-172)
- [x] Rust stochastic reply revisit — **NO-GO** (M-173)
- [x] `search_leave_weighted_rack_sample` shipped (M-174–M-175)
- [x] PV / deepening go/no-go — **GO** on PV-first reorder (M-176)
- [x] `search_depth2_pv_candidate_first` shipped (M-177)
- [x] Endgame implementation spec (M-178)
- [x] Endgame alignment tests + results stub (M-179)
- [x] Late-game audit memo ≥3 seeds (M-180)
- [x] **EX-200** prereg + SC-RUN 5g (leave-weight **0.25**)
- [x] **EX-201** prereg + SC-RUN 5g (PV-first on EX-200 package)
- [x] **M-185** hasty-cgp guardrail 5g
- [x] Phase synthesis + pytest gate (M-186)

**Still open (not checked)**

- [ ] Rung 13 **`significant_win`** on preregistered confirm panel
- [ ] Rust-native **`level5_mix`** / full stochastic reply (owner override of M-122/M-173)
- [ ] GADDAG wired into **default** rust root gen (needs new profile + prereg)
- [ ] Macondo negamax **move-by-move** EG parity vs our `solve_exact`
- [ ] **EX-200** optional 10g confirm (`20263621`–`20263630`; eligible when SC-RUN mean **> −40**)
- [ ] Rungs 14–18 ladder execution (gated on rung 13)

### Evidence baseline (why incremental knobs stalled)

| Panel | Mean spread (95% CI) | Gate |
| --- | --- | --- |
| EX-182 confirm 10g | **+15.3** (−58.7 to +89.3) | ambiguous — **lead court** |
| EX-196 SC-RUN 5g | **+115.6** (−21.7 to +252.9) | ambiguous (tail-driven) |
| EX-196 confirm 10g | **−3.1** (−72.6 to +66.4) | ambiguous — optimistic 5g did not hold |
| EX-197 (gap 8.0) 5g | **+10.4** (−62.8 to +83.6) | ambiguous — cap-hit ↓, spread not ↑ |
| EX-198 (margin weight 0.05) 5g | **−81.0** (−173.2 to +11.2) | **loss-leaning** — falsified (`M-169`) |
| EX-199 (trial rebalance k=4) 5g | **−59.6** (−114.1 to −5.1) | **loss-leaning** — falsified (`M-169`) |
| EX-200 (leave-weight rack 0.25) 5g | **−5.0** (−70.5 to +60.5) | **ambiguous** — best recent simming 5g; not promoted (`M-186`) |
| EX-201 (+ PV candidate-first) 5g | **−33.2** (−122.9 to +56.5) | **ambiguous** — worse than EX-200 on 5g (`M-186`) |

Serial B (throughput + M-99 gap) **falsified** “small change alone clears rung 13.” See `AI_Vault/experiments/M-144_rung13_serial_b_synthesis.md`.

## What “Stockfish-like” means here

| Chess (Stockfish) | Scrabble / mitsake | Status |
| --- | --- | --- |
| Deep search + pruning | Depth-2 rollouts @ **1200 ms**, **~90%+ cap-hit** vs simming | **Binding** |
| Strong eval | Equity + leave + **legacy** utility; **max_score** reply in rollouts | **Weak vs simming** (EX-028, EX-185, M-99) |
| Single fast engine | Rust partial; Python depth-2 for some courts | **Backend split** blocks promotion (EX-185/188) |
| Reproducible games | Same seed can differ across reruns (EX-196) | **Forensics gap** |
| Long tuning loop | `EX-###` + ladder discipline | **Strength**; intent allows faster path when gains are real |

Scrabble is a **POMDP**: simming runs **nested MC + EG**; our court is **shallow depth-2** with **mis-calibrated reply** under a **fixed clock**. Knobs on the same policy class (ms, trials, gap) have **diminishing returns** without **search-core** change.

## Tier A — Minor overhauls (necessary, not sufficient)

| Item | Module | Roadmap hook | Expected lift |
| --- | --- | --- | --- |
| ✅ Turn-level replay + spread timeline | observability | M-145–M-146 | **Diagnostic** — where games slip |
| ✅ Determinism / replay contract | observability | M-147 | **Science** (dual-run **FAIL** documented) |
| ✅ `pair_trial_samples` in rust | effort-allocation | M-151 | Variance ↓ modestly (parity + eligibility) |
| ✅ Endgame parity work | endgame-parity | M-152 memo | Late-game losses (memo; no EG impl) |
| ✅ Bench velocity | bench-velocity | M-148 | Faster R&D (memo **GO** parallel games) |
| ✅ M-99 trace v2 (top-k + Macondo reply) | calibration-pipeline | M-149–M-150 | Better one-knob fits (v2a; `macondo_reply` still null) |
| ✅ GADDAG spike (not default) | movegen | M-187–M-188; owner **GO** M-171 | Parity on crowded fixture; **NO-GO** champion default (`M-188`) |

**Falsified as sufficient alone:** ms cap widen, trials=12 (EX-176 HOLD), gap-only (EX-191/197), throughput slice C alone (EX-196 10g).

## Tier B — Major overhauls (ladder supremacy)

### B1 — search-core: belief-aware simulation

- ⬜ **Rust-native stochastic reply** aligned with simming (M-122 / M-173 **NO-GO**; Python-only `level5_mix` not ported).
- ✅ **Explicit belief (narrow)** — `search_leave_weighted_rack_sample` + klv2-weighted opponent draws (M-172–M-175; **EX-200** 5g **ambiguous**, not promoted).
- ✅ **Utility aligned with match outcome** — `search_match_margin_weight` (M-158; **EX-198** 5g **falsified**).

**Exit:** **EX-198** + **EX-200** run; neither clears rung 13; mechanism fields in JSON/traces (M-163). Full infer-style belief remains **open**.

### B2 — effort-allocation: clock-smart search

- ✅ **Critical-position trial budget** — `search_depth2_trial_rebalance_top_k` (M-161; **EX-199** cap-hit ↓ vs EX-198, spread still **falsified**).
- ✅ **PV candidate-first reorder** — `search_depth2_pv_candidate_first` (M-177; **EX-201** 5g **ambiguous**, worse mean than EX-200 on 5g).
- ⬜ Wall-clock progressive deepening across plies (not shipped; M-176 rejected alternatives).

**Exit:** Cap-hit/ms improved on some panels; simming spread **not** improved vs EX-196 baseline (`M-169`, `M-186`).

### B3 — endgame-parity

- ✅ **Implementation spec** (M-178) + **fixture/oracle slice** (M-179, `test_m179_endgame_alignment.py`).
- ✅ **Late-game audit** memo linking timeline seeds + cap-hit (M-180).
- ⬜ Full Macondo simming / negamax **move agreement** on held-out CGPs (M-98 scope beyond slice).

**Exit:** Diagnostic support for rung 14; **not** a ladder clear. Optional **EX-202** diagnostic remains unrun.

### B4 — calibration-pipeline at scale

- M-99 fictitious play: offline reply stats → **one** online knob per EX.

**Exit:** Held-out EX beats EX-182 with CI; reply error ↓ on loss paths.

### B5 — ladder-execution (gated)

- Rungs 14–18 per `tasks/plan.md` **only after** rung 13 **`significant_win`**.

### B6 — human-track (optional, P4)

- Analyze UI, study tools — after credible OSS ladder lead (`docs/plan/six-month-strength-roadmap.md`).

## Commands

From `ai-vault-scrabble/`:

```text
.\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py ...  # after EX-### prereg
```

✅ Observability: `scripts/game_timeline_replay.py` → JSONL under `AI_Vault/experiments/traces/` (M-145+).

## Project structure (target modules)

| Path | Role |
| --- | --- |
| `docs/spec/SPEC-mitsake-ladder-supremacy.md` | This initiative spec |
| `docs/spec/CAPABILITY-MAP-mitsake-ladder-supremacy.md` | Module ids + build order |
| `scrabble_native/` | search-core, effort-allocation |
| `scrabble_engine/agents.py` | SearchAgent, court kwargs |
| `scripts/m99_trace_harvest.py` | Trace harvest (extend for v2) |
| `scripts/ops_dashboard/` | Live dashboard (links this spec) |
| `tasks/plan.md` | Phase promotion when owner approves new LOOP |

## Testing strategy

- ✅ Pytest gate on every code slice; rust parity when touching search/movegen (incl. `test_gaddag_parity.py`, `test_m174_m177_pomdp_knobs.py`, `test_m179_endgame_alignment.py`).
- ✅ Strength: prereg → JSON → results md with **mean spread (95% CI)** (EX-198–EX-201, M-185 guard).
- ✅ Observability: replay scripts tested on fixed seed smoke (no strength claim).

## Boundaries

**Always:** State one coherent hypothesis per `EX-###`; register fresh seeds; pair spread with 95% CI; label backend and compute budget on panels; distinguish exploration from promotion.

**Ask first:** New initiative LOOP in `tasks/todo.md`; champion-default changes still require adoption review. The owner has authorized multi-component exploration packages and exploration budgets up to 6000 ms; those no longer need separate approval. A higher-budget or Python result cannot substitute for the formal Rust promotion panel.

**Never:** Claim rung 13 cleared on ambiguous CI; tune on held-out promotion seeds; present a high-budget-only result as an EX-182 court clear; weaken the quality floor in `CONSTRAINTS.md`.

## Open questions (owner)

1. **Rung 13 strategy:** Double down on **EX-182 rust + search-core** vs owner-gated **EX-185 Python bridge** (EX-189 10g ambiguous)?
2. **Clock:** Stay **1200 ms** for ladder equity vs iso-wall ms for engineering proofs only?
3. **Active LOOP:** [`SPEC-search-core-reply-calibration.md`](SPEC-search-core-reply-calibration.md) — `S-SEARCH-CORE-REPLY-CAL` (M-205–M-215); **EX-204** strength panel; tasks in `tasks/todo.md`.
4. **Human track:** Parallel P4 or strictly after rung 17/18?

## Related vault syntheses

- `AI_Vault/experiments/M-100_rung13_explore_synthesis.md` — explore map M-93–M-99
- `AI_Vault/experiments/M-144_rung13_serial_b_synthesis.md` — serial B exit
- `AI_Vault/experiments/M-169_tier_b_search_synthesis.md` — Tier B search exit (EX-198/199)
- `AI_Vault/experiments/M-186_tier_b_pomdp_core_synthesis.md` — Tier B POMDP-core exit (EX-200/201)
- `AI_Vault/STRENGTH_CROSS_DISCIPLINE_NOTES.md` — mechanism table

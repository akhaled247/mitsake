# Spec: mitsake ladder supremacy (“Stockfish of Scrabble”)

**Status:** Draft v1 (2026-10-24) — owner review before new initiative LOOP  
**Intent:** [`docs/intent/scrabble-ai.md`](../intent/scrabble-ai.md)  
**Active ladder plan:** [`tasks/plan.md`](../../tasks/plan.md) (`NWL23-MACONDO-ELITE`)  
**Quality contract:** [`CONSTRAINTS.md`](../../CONSTRAINTS.md)  
**Capability map:** [`CAPABILITY-MAP-mitsake-ladder-supremacy.md`](CAPABILITY-MAP-mitsake-ladder-supremacy.md)

## Assumptions (proceed unless corrected)

1. **North star:** Strongest **open-source** engine on the **Macondo ladder** (simming → elite), fair harness — not “beat humans in six months” without a separate human track.
2. **NWL23** formal lexicon; no importing Quackle/Macondo source into mitsake.
3. **Rung 13** (`macondo-simming`) remains the critical gate; **M-20+** (rungs 14–18) stays deferred until preregistered **`significant_win`**.
4. Strength claims on **rust lead court** (EX-182-class); Python-only promotion paths are not ladder clears.

## Objective

Close **rung 13** with **`significant_win`**, then execute **rungs 14–17** and **rung 18 elite**, so mitsake matches the intent doc’s “Stockfish of Scrabble” bar on reproducible panels.

### Initiative success criteria

| Milestone | Criterion |
| --- | --- |
| Rung 13 | **`significant_win`** on confirm vs `macondo-simming` (95% CI lower **> 0**, preregistered court) |
| Rungs 14–17 | Each **CLEARED** per `docs/spec/strength-phase-s4-macondo-ladder.md` |
| Rung 18 | Elite panel passed or owner-documented SKIP |
| Engineering | One **rust-eligible** lead court for simming strength claims |
| Regression | `.\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q` exit 0 |

### Evidence baseline (why incremental knobs stalled)

| Panel | Mean spread (95% CI) | Gate |
| --- | --- | --- |
| EX-182 confirm 10g | **+15.3** (−58.7 to +89.3) | ambiguous — **lead court** |
| EX-196 SC-RUN 5g | **+115.6** (−21.7 to +252.9) | ambiguous (tail-driven) |
| EX-196 confirm 10g | **−3.1** (−72.6 to +66.4) | ambiguous — optimistic 5g did not hold |
| EX-197 (gap 8.0) 5g | **+10.4** (−62.8 to +83.6) | ambiguous — cap-hit ↓, spread not ↑ |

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
| 🔄 GADDAG | movegen | M-171 owner **GO**; M-187–M-188 (supersedes M-111 DEFER for `S-TIER-B-POMDP-CORE`) | Root-gen throughput on crowded boards |

**Falsified as sufficient alone:** ms cap widen, trials=12 (EX-176 HOLD), gap-only (EX-191/197), throughput slice C alone (EX-196 10g).

## Tier B — Major overhauls (ladder supremacy)

### B1 — search-core: belief-aware simulation

- **Rust-native stochastic reply** aligned with simming (not Python-only `level5_mix` — M-122 NO-GO until rust port + parity).
- **Explicit belief** in rollouts (infer-style), not only hidden-rack CGP for opponent.
- ✅ **Utility aligned with match outcome** — `search_match_margin_weight` (M-158; **EX-198** 5g **falsified**).

**Exit:** ~~New preregistered **court package**~~ — **EX-198** run; did **not** beat EX-182 spread; mechanism in JSON/traces (M-163).

### B2 — effort-allocation: clock-smart search

- ✅ **Critical-position trial budget** — `search_depth2_trial_rebalance_top_k` (M-161; **EX-199** cap-hit ↓ vs EX-198, spread still **falsified**).
- Progressive deepening / move ordering and PV-style reuse within rust depth-2.

**Exit:** Partial on cap-hit/ms only; simming spread **not** improved vs EX-196 baseline (`M-169_tier_b_search_synthesis.md`).

### B3 — endgame-parity

- Align our `solve_exact` path with Macondo simming / harness EG (M-98 → implementation).

**Exit:** Fewer late inflection losses; rung 14 `simming-no-eg` diagnostic support.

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

- Pytest gate on every code slice; rust parity when touching search/movegen.
- Strength: prereg → JSON → results md with **mean spread (95% CI)**.
- Observability: replay scripts tested on fixed seed smoke (no strength claim).

## Boundaries

**Always:** One knob per `EX-###`; register seeds; pair spread with 95% CI; label rust vs Python on panels.

**Ask first:** New initiative LOOP in `tasks/todo.md`, champion default, ms-cap ladder changes, multi-knob courts, EX-185-class Python promotion over EX-182 rust. (**GADDAG:** owner undefer in `S-TIER-B-POMDP-CORE` — see `M-171_owner_gaddag_undefer.md`.)

**Never:** Claim rung 13 cleared on ambiguous CI; tune on held-out validation seeds; weaken `CONSTRAINTS.md` without owner decision.

## Open questions (owner)

1. **Rung 13 strategy:** Double down on **EX-182 rust + search-core** vs owner-gated **EX-185 Python bridge** (EX-189 10g ambiguous)?
2. **Clock:** Stay **1200 ms** for ladder equity vs iso-wall ms for engineering proofs only?
3. **Next LOOP id:** e.g. `S-RUNG13-POMDP-CORE` vs post–M-144 ad-hoc tasks?
4. **Human track:** Parallel P4 or strictly after rung 17/18?

## Related vault syntheses

- `AI_Vault/experiments/M-100_rung13_explore_synthesis.md` — explore map M-93–M-99
- `AI_Vault/experiments/M-144_rung13_serial_b_synthesis.md` — serial B exit
- `AI_Vault/STRENGTH_CROSS_DISCIPLINE_NOTES.md` — mechanism table

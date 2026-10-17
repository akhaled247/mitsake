# Implementation plan: six-month strength initiative

## Overview

Roadmap: [`docs/plan/six-month-strength-roadmap.md`](../docs/plan/six-month-strength-roadmap.md).  
**Quality contract:** [`CONSTRAINTS.md`](../CONSTRAINTS.md).

---

## P1 — Beat heuristic (SC-1) — **complete**

**LOOP:** `LOOP|initiative=P1-beat-heuristic|constraints=CONSTRAINTS.md|open_tasks=0|last_gate=PASS`

Champion `champion-guarded-legacy-depth1` (EX-041). P0 panel mean **+4.0** vs heuristic; paired Δ vs legacy CI lower **+13.61**.

Historical detail retained in git history of this file; task evidence in [`todo.md`](todo.md) completed section.

---

## P2 — Open-source leadership (SC-2) — **active**

**Goal:** Mean spread **> 0** vs pinned Macondo (or Quackle) on held-out ENABLE seeds, external process only, artifacts under `AI_Vault/experiments/bench-external/`.

**LOOP:** `LOOP|status=HALTED|reason=sc2_not_met_macondo_ex043;quackle_not_started_lexicon_tbd|open_tasks=2`

### Evidence so far

| Item | Status |
| --- | --- |
| Opponent pin | Macondo `14c080b57608` in `docs/plan/benchmark-opponents.md` |
| Seed blocks | EX-042 `20261681`–`20261700`; EX-043 compat `20261701`–`20261703`, prefix `20261711`–`20261720` |
| Prereg | `EX-042_oss_macondo_preregistration.md`, `EX-043_macondo_cgp_protocol_preregistration.md` |
| Harness | `macondo_*` bridge + `scripts/ex043_macondo_panel.py` |
| Prefix panels | EX-042 **−3.6** (unfair CGP); EX-043 **−4.9** (fair CGP) — both **REJECT** |
| SC-2 | **Not met** vs Macondo; Quackle not run (ENABLE-fair lexicon TBD) |

### Architecture

- One intervention per `EX-###` (EX-042 = Macondo panel only).
- Forbidden seeds enforced via `scrabble_engine/benchmark_seeds.py`.
- Merge path produces `match_eval`-shaped JSON with `bench_external: true`.

### Task list

See [`todo.md`](todo.md) P2 section.

### References

- Spec SC-2: `docs/spec/scrabble-strength-initiative.md`
- Protocol: `docs/plan/bench-external-protocol.md`
- Champion: `AI_Vault/CHAMPION_REGISTRY.md`

---

## S2 — Strength toward SC-2 (reply-and-search) — **planned**

**Spec:** [`docs/spec/strength-toward-sc2.md`](../docs/spec/strength-toward-sc2.md) (draft — **approve before implementation**).  
**LOOP:** `LOOP|status=HALTED|reason=ex044_runtime_gate|open_tasks=S2-9_optional|last_gate=pytest_PASS_261`

P2 harness is **done**; SC-2 failed on **strength**, not protocol. This track improves search under vault rules, then re-enters P2 OSS prefix only if internal gates pass.

### Architecture decisions

| Decision | Rationale |
| --- | --- |
| Heuristic panel **before** OSS prefix | Cheaper iteration; same champion config as `match_eval` |
| **EX-044** = simulation budget only | One intervention; addresses variance (EX-030/031 lineage) without replaying EX-036 |
| **EX-045** = depth-2 bounded (optional lane 2) | Separate prereg; runtime gate before any 40-game claim |
| **EX-046** = OSS Macondo prefix retry | Reuses EX-043 protocol; **new seed block**; only after SC-INT prefix pass or owner OSS-only sign-off |
| Quackle | **EX-047+** spike: ENABLE-fair lexicon doc + install check; not mixed with EX-044 |

### Dependency graph

```text
S2 spec approve
    └── EX-044 prereg + seeds
            ├── runtime probe (4 games or timing script)
            ├── heuristic prefix 10 (paired champion vs variant)
            ├── [checkpoint: human review]
            ├── main 40 OR reject → vault results
            └── if adopt / sign-off → EX-046 OSS prefix 10
EX-045 (optional, after EX-044 reject OR owner parallel OK)
```

### Task list

See [`todo.md`](todo.md) section **S2 — Strength toward SC-2**.

### Checkpoints

| After | Gate |
| --- | --- |
| Tasks S2-1–S2-2 | Spec approved; prereg + seeds registered |
| Tasks S2-3–S2-4 | Runtime projection ≤ 1200 s for 40-game; pytest pass |
| Task S2-5 | Prefix JSON + results md; kill or continue |
| Task S2-6 | Human review before OSS |
| Task S2-7 | OSS artifact or documented HALT |

### Risks

| Risk | Impact | Mitigation |
| --- | --- | --- |
| Higher trials blow wall cap | High | 4-game timing probe first; prereg ceiling |
| Heuristic gain doesn’t transfer to Macondo | Med | Expected; SC-2 remains final exam |
| Quackle lexicon mismatch | Med | Defer to EX-047; don’t block EX-044 |

### Open questions

- OSS-only bet without promotion? (spec § Open questions)
- Parallel EX-045 vs sequential after EX-044?

---

## R1 — Rust engine rewrite (performance) — **parity done; hot-path port pending**

**Spec:** [`docs/spec/rust-engine-rewrite.md`](../docs/spec/rust-engine-rewrite.md) (approved 2026-10-17)  
**LOOP:** `LOOP|initiative=R1-rust-engine|constraints=CONSTRAINTS.md|open_tasks=R1-P|last_gate=pytest_PASS_278|last_slice=R1-12|sc_perf_1=MISS|status=PLAN_R1-P`

**Intent:** Port the **hot path** (game step, movegen, champion depth-1 search) into Rust while keeping Python for bench harness and vault scripts. Strength unchanged until separate experiments say otherwise.

**Status (2026-10-17):** R1-0b–R1-13 parity/integration slices are largely complete; **SC-PERF-1 missed** (rust/python wall ratio **1.023** on 40-game panel — `R1-12_sc_perf_1_results.md`). Behavior parity holds (40/40 spreads match); **no wall-time win** because production still runs rollout/reply (and exact endgame) in Python. See **R1-P** below.

**Starting assets:** ~900 LOC Rust (`scrabble_native/`), PyO3 wheel, parity tests (`test_native_max_score.py`, `test_best_play.py`); ~4.5k LOC core Python; ~4.6k LOC pytest.

### Architecture decisions

| Decision | Rationale |
| --- | --- |
| **Expand existing crate**, not greenfield repo | Trie + max/best movegen already shipped; avoids second GADDAG |
| **Python as oracle** during migration | Current tests are the contract; Rust proves equivalence |
| **Vertical slices** | Each phase delivers `cargo test` + pytest parity before next |
| **match_eval last integration** | Avoid breaking `EX-###` JSON until `choose` parity on seeds |
| **Rust default after R1-11** | Owner: default backend is Rust; `SCRABBLE_ENGINE=python` debug-only until promotion logged |
| **Web removed** | Drop `web_server` / `web/` early (R1-0b); no HTTP surface in R1 |

### Dependency graph

```text
R1-0b remove web UI (owner: no browser stack)
R1-0 baseline metrics
    └── R1-1 crate layout + CI cargo test
            └── R1-2 board/score parity
                    └── R1-3 game rules parity
                            └── R1-4 lexicon/trie load
                                    └── R1-5 generate_plays parity
                                            └── R1-6 heuristic parity
                                                    └── R1-7 search depth-1 legacy parity
                                                            ├── R1-8 full-game choose parity (smoke seeds)
                                                            ├── R1-9 exact endgame parity (≤6 tiles)
                                                            └── R1-10 PyO3 SearchAgent + env flag
                                                                    └── R1-11 match_eval rust backend
                                                                            └── R1-12 perf panel + artifact
R1-13 guard / sampling kwargs (optional after R1-11)
```

### Timeline (reasonable, early-stage codebase)

Assumes **one focused slice per session**, vault pytest gate each checkpoint, no web rewrite.

| Phase | Tasks | Calendar (part-time) | Calendar (focused) |
| --- | --- | --- | --- |
| Foundation | R1-0 – R1-3 | ~2 weeks | ~1 week |
| Movegen | R1-4 – R1-5 | ~1.5 weeks | ~4–5 days |
| Agents | R1-6 – R1-8 | ~2.5 weeks | ~1.5 weeks |
| Endgame + API | R1-9 – R1-11 | ~2 weeks | ~1 week |
| Perf proof | R1-12 – R1-13 | ~1 week | ~3–4 days |
| **Total to rust `match_eval` champion path** | | **~8–10 weeks** | **~4–6 weeks** |

Does **not** include: depth-2 default, full web in Rust, or Quackle/Macondo import.

### TDD policy (all R1 tasks)

1. **RED:** Add failing parity test (pytest and/or `scrabble_native` `#[test]`) against Python oracle or frozen fixture.
2. **GREEN:** Minimal Rust (or bridge) to pass.
3. **REFACTOR:** With suite green; no behavior change.
4. **Gate:** `cd ai-vault-scrabble && python -m pytest --tb=line --override-ini addopts= -q` and `cargo test` in `scrabble_native/`.

### Checkpoints

| After | Gate |
| --- | --- |
| R1-3 | Board + game rules parity tests green; full pytest unchanged |
| R1-7 | `choose` parity on audit fixtures; pytest green |
| R1-11 | 2-game smoke `match_eval` JSON fields match Python backend |
| R1-12 | SC-PERF-1 artifact + owner review before default promotion |

### Risks

| Risk | Impact | Mitigation |
| --- | --- | --- |
| Parity drift on sampling flags | High | R1-13 matrix; isolated seeds |
| Endgame subtlety | Med | Port only after R1-8; reuse oracle tests |
| Dual maintenance | Med | Time-box Python path; flag rust backend |
| Scope creep (full UI rewrite) | High | Explicit non-goal in spec |

### Task list

See [`todo.md`](todo.md) section **R1 — Rust engine rewrite**.

### Owner decisions

- **Rust default** after integration (`D-R1-1`).
- **Web server removed** for this initiative (`D-R1-1`).

---

## R1-P — Hot-path Rust port (performance) — **planned 2026-10-17**

**Goal:** Move **measured** wall time out of Python by porting the champion decision loop end-to-end in Rust, not only root `list_plays`. Re-run SC-PERF-1 after each major slice; promote default backend only per `D-R1-1` + vault.

**Plan approval:** Owner review required before first R1-P build slice (this section).

### Where time goes today (evidence)

| Source | Finding |
| --- | --- |
| `profile_analyze_opening_interpretation.md` | ~21 `generate_plays` calls per `choose` (1 root + 20 sims); **movegen + scoring dominates** |
| `profile_EX-027_*` (champion 6×4) | **`reply_fraction` ~0.87–0.97** of rollout ms — opponent `generate_plays_max_score` |
| `native_bridge.native_search_choose` | Rust **root** `list_plays` → marshal all plays to Python → Python **trials + `_rollout_trial_value`** |
| `scrabble_native.search_choose` | Full depth-1 loop **already in Rust** (`search.rs`) but **not wired** from `agents.py` |
| R1-12 40-game panel | `search_backend=rust` still **`movegen_backend=python`**; exact endgame **on** — python `solve_exact` + reply path unchanged |

**Implication:** Priority order is **(1) wire Rust `search_choose`**, **(2) keep reply max-score in Rust** (no per-trial Python), **(3) trim PyO3 churn**, **(4) exact endgame / duplicate root gen**, **(5) re-benchmark**.

### Architecture decisions (R1-P)

| Decision | Rationale |
| --- | --- |
| **Wire existing `search_choose` before new algorithms** | Rust rollout+reply exists; production bypasses it |
| **One choose ≈ one PyO3 round-trip** | Return final `Move` + updated RNG state; avoid materializing full play lists in Python per ply |
| **`SCRABBLE_ENGINE=rust` enables native reply for champion path** | Split `SCRABBLE_NATIVE` caused R1-12 to measure rust search with python reply; unify or auto-enable for panels |
| **PERF-0 before each slice** | 3-position profile + 2-game panel row prevents “optimized the wrong layer” |
| **Exact endgame: port or measure separately** | Option B (Python exact) blocks SC-PERF-1 on endgame-heavy games until ported or benchmark excludes exact |

### Dependency graph (R1-P)

```text
R1-14 PERF-0 attribution (reply / root / exact % on champion kwargs)
    └── R1-15 Wire native_search_choose → scrabble_native.search_choose (+ RNG parity)
            ├── Checkpoint: micro-bench crowded + opening; R1-8 smoke green
            └── R1-16 Dedupe exact-path / stats-only root movegen (no double list_plays)
                    ├── R1-17 Exact endgame Rust port OR scoped benchmark + Option B close
                    └── R1-18 Native reply policy when rust engine (agents + panel flags)
                            └── R1-19 SC-PERF-1 re-run (40-game artifact)
                                    └── R1-20 D-R1-1 promotion (only if R1-19 pass + gates)
```

### Checkpoints (R1-P)

| After | Gate |
| --- | --- |
| R1-15 | `test_rust_search_parity.py` + `test_rust_full_game_parity.py`; profile shows reply work in Rust (reply_fraction → 0 on rust path) |
| R1-16–R1-18 | 2-game `run_strength_panel --search-engine rust` wall **<** R1-12 python 40-game **per-game** average (documented, not strength claim) |
| R1-19 | SC-PERF-1 ratio ≤ **0.50** vs R1-12 python baseline **or** documented miss + next hypothesis |
| R1-20 | `DECISION_LOG` + default rust only if R1-19 pass |

### Risks (R1-P)

| Risk | Impact | Mitigation |
| --- | --- | --- |
| RNG / tie-order drift | High | Existing parity tests; expand seeds if needed |
| PyO3 RNG bridging bugs | Med | Round-trip `rng_state` tests; match `random.Random.getstate()` |
| Exact endgame port scope | High | R1-17 fork: port vs benchmark without exact for perf-only row |
| False perf wins (2-game only) | Med | Require 40-game SC-PERF-1 for promotion |

### Open questions (owner)

1. When `SCRABBLE_ENGINE=rust`, should **`SCRABBLE_NATIVE=1` be implicit** for champion reply (breaking change for debug)?
2. SC-PERF-1 re-run: same **`search_exact_endgame=true`** as champion, or add **perf-only** row with exact off?
3. Accept **R1-9 Option B** permanently and only port exact if perf requires it?

### Task list

See [`todo.md`](todo.md) § **R1-P — Hot-path Rust port**.

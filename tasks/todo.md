# Todo: six-month strength initiative

Plan: [`plan.md`](plan.md)

---

## S2 — Strength toward SC-2

**Spec:** [`docs/spec/strength-toward-sc2.md`](../docs/spec/strength-toward-sc2.md)  
**LOOP:** `LOOP|status=HALTED|reason=ex044_runtime_gate|open_tasks=S2-9_optional|last_gate=pytest_PASS_261|last_slice=S2-3`

### Task S2-1: Spec approval

**Description:** Owner reviews `strength-toward-sc2.md` (objective, forbidden moves, SC-INT / SC-2 gates).

**Acceptance criteria:**

- [x] Spec approved or edited with owner sign-off in vault/checkpoint — `D-S2-1` in `DECISION_LOG.md`; spec status approved 2026-10-17
- [x] Open questions (OSS-only bet, EX-045 parallel) resolved or defaulted in spec — defaults in `strength-toward-sc2.md` § Open questions

**Verification:** Checkpoint note or `DECISION_LOG` one-liner.

**Dependencies:** None  
**Files:** `docs/spec/strength-toward-sc2.md`  
**Scope:** S

---

### Task S2-2: EX-044 preregistration (simulation budget)

**Description:** Preregister higher `trials` / `candidates` and optional `pair_trial_samples`; new held-out seed block in `benchmark-seeds.md`; prefix kill rules + runtime ceiling.

**Acceptance criteria:**

- [x] `AI_Vault/experiments/EX-044_simulation_budget_preregistration.md`
- [x] Seeds documented (not overlapping forbidden / prior EX panels) — `docs/plan/benchmark-seeds.md` EX-044 block `20261721+`
- [x] `EXPERIMENT_REGISTRY.md` row (planned) — EX-044 planned row added

**Evidence:** `pytest` `tests/test_ex044_simulation_budget.py` — `validate_panel_seeds(20261721, 40)` ok; `scripts/ex044_simulation_budget.py` constants match prereg

**Verification:** File exists; seeds grep clean in `benchmark_seeds.py` tests.

**Dependencies:** S2-1  
**Files:** `AI_Vault/experiments/EX-044_*`, `docs/plan/benchmark-seeds.md`  
**Scope:** S

---

### Task S2-3: EX-044 runtime probe

**Description:** 4-game (or prereg) timing on new seeds for variant vs champion; project 40-game wall.

**Acceptance criteria:**

- [x] Artifact JSON with wall seconds per game — `EX-044_simulation_budget_probe_20261721_4games.json`
- [x] **SC-RUN:** projected combined wall ≤ 1200 s or **STOP_AT_RUNTIME_GATE** documented in results md — **STOP** conservative **5605.9 s**; `EX-044_simulation_budget_results.md`, `D-044`

**Verification:** `python scripts/ex044_simulation_budget.py --stage probe` exit 3; wall 335.8 s probe run 2026-10-17

**Dependencies:** S2-2  
**Files:** `scripts/ex044_simulation_budget.py` (if new), `AI_Vault/experiments/EX-044_*`  
**Scope:** M

---

### Task S2-4: EX-044 heuristic prefix (10 games) — **skipped**

**Description:** Paired or A/B panel per prereg: variant vs current champion on heuristic, prefix 10.

**Acceptance criteria:**

- [x] Skipped — runtime STOP (`S2-3`); no prefix JSON
- [x] Kill rule N/A — prefix not run

**Verification:** Artifact path cited; pytest pass.

**Dependencies:** S2-3 (runtime pass)  
**Files:** `AI_Vault/experiments/`, runner script  
**Scope:** M

---

### Checkpoint: After S2-4

- [x] `python -m pytest --tb=line --override-ini addopts= -q` exit 0 — 261 passed 2026-10-17
- [x] Prefix outcome recorded — **STOP_AT_RUNTIME_GATE** (no prefix panel)
- [x] **Human review** — OSS **no** without SC-INT (`D-S2-1` + runtime STOP); see S2-6

---

### Task S2-5: EX-044 main panel (40 games) — **skipped**

**Description:** Run only if prefix passes prereg continue rule (e.g. mean spread > 0 and ≥ +5 vs champion on prefix, or owner fast-path).

**Acceptance criteria:**

- [x] Skipped — runtime STOP; no 40-game JSON
- [x] No default change — champion unchanged

**Verification:** `match_eval` or strength panel command from prereg.

**Dependencies:** S2-4 continue  
**Scope:** M

---

### Task S2-6: Human gate — OSS retry

**Description:** Confirm whether to run EX-046 OSS prefix (promotion, prefix pass, or documented OSS-only bet).

**Acceptance criteria:**

- [x] Decision in checkpoint or `DECISION_LOG` — **no EX-046**; no SC-INT continue; OSS-only bet declined per `D-S2-1` (`session_checkpoints/2026-10-17-session43-ex044-runtime-stop.md`)
- [x] P2 remains HALT until new hypothesis / lower-cost internal lane

**Verification:** Vault entry.

**Dependencies:** S2-4 or S2-5  
**Scope:** XS

---

### Task S2-7: EX-046 OSS Macondo prefix (10 games) — **skipped**

**Description:** New prereg + seeds; `ex043_macondo_panel.py`; fair CGP protocol unchanged.

**Acceptance criteria:**

- [x] Skipped — S2-6 no-go; no `EX-046_*` artifacts
- [x] SC-2 not claimed

**Verification:** JSON fields present; no claim without artifact.

**Dependencies:** S2-6 go  
**Files:** `AI_Vault/experiments/`, `benchmark-seeds.md`  
**Scope:** M

---

### Task S2-8 (optional): EX-045 depth-2 bounded — lane 2 — **skipped**

**Description:** Separate prereg for depth-2 rollout; runtime gate then prefix 10 vs heuristic. **Do not start** until owner answers parallel vs sequential (spec open question).

**Acceptance criteria:**

- [x] Skipped — owner sequential default; not started this session (EX-044 STOP does not auto-run EX-045)

**Verification:** Same as EX-044 pattern.

**Dependencies:** S2-1; EX-044 outcome or owner parallel OK  
**Scope:** M

---

### Task S2-9 (deferred): Quackle spike EX-047+

**Description:** Document ENABLE-fair lexicon path; verify pin `35e11bb21a3b` install; no strength claim.

**Acceptance criteria:**

- [ ] `benchmark-opponents.md` updated with lexicon decision or blocker

**Dependencies:** None (parallel to S2-2+)  
**Scope:** S

---

## P2 — OSS leadership (SC-2)

**LOOP:** `LOOP|initiative=P2-oss|constraints=CONSTRAINTS.md|open_tasks=2|last_gate=pytest_PASS_258`

### Task P2-1: EX-042 preregistration — DONE

- [x] Opponent pin + seed block + kill rules — `EX-042_oss_macondo_preregistration.md`
- [x] `benchmark-opponents.md`, `benchmark-seeds.md` updated

### Task P2-2: Harness + protocol — DONE

- [x] `scrabble_engine/benchmark_seeds.py` (shared guards)
- [x] `scripts/run_bench_external.py` (manifest / merge / smoke-internal)
- [x] `docs/plan/bench-external-protocol.md`
- [x] Tests: `tests/test_bench_external.py`

### Task P2-3: Prefix panel (10 games) — DONE (kill)

- [x] Macondo v0.13.8 + ENABLE1.kwg (wolges)
- [x] Pilot + prefix JSON `EX-042_macondo_prefix_20261681_10games.json`
- [x] Results md — mean spread **−3.6** → **REJECT** per prereg

### Task P2-3b: EX-043 CGP protocol + prefix retry — DONE (kill)

- [x] Compat smoke `20261701`–`20261703` (rank1_rate 1.0)
- [x] Prefix JSON `bench-external/EX-043_macondo_prefix_20261711_10games.json`
- [x] Results md — mean spread **−4.9** → **REJECT** per prereg

### Task P2-4: Main panel + SC-2 claim — **blocked on S2**

- [ ] **Resume via S2-7 (EX-046)** after internal strength gate — **HALTED** EX-044 runtime STOP; see `EX-044_simulation_budget_results.md`, `D-044`
- [ ] Quackle → **S2-9** (EX-047+); Macondo stronger bot → separate new `EX-###`

---

## P1 — Beat heuristic — completed

**LOOP:** `LOOP|initiative=P1-beat-heuristic|gate=PASS|open_tasks=0|last_slice=EX-041`

- [x] EX-036 prefix (D-036 REJECT)
- [x] EX-041 adopt (D-041)
- [x] SC-1 paired bar

### Task 7: EX-037 preregistration (deferred)

- [ ] Prereg when revisiting rollout utility on `20261651+`

### Task 10 (superseded by S2)

- [ ] Moved to **S2-2 EX-044** simulation budget (was mislabeled EX-043)

---

## R1 — Rust engine rewrite (performance)

**Spec:** [`docs/spec/rust-engine-rewrite.md`](../docs/spec/rust-engine-rewrite.md)  
**Plan:** [`plan.md`](plan.md) § R1  
**LOOP:** `LOOP|initiative=R1-rust-engine|constraints=CONSTRAINTS.md|open_tasks=R1-P-7|last_gate=pytest_PASS_278|last_slice=R1-12|sc_perf_1=MISS|plan=R1-P-approved-pending`

**Plan approval:** Owner approved R1 plan 2026-10-17 (`D-R1-2`). R1-0b–R1-1 completed 2026-10-17 (constraint-gated loop).

**TDD (every task):** RED parity test → GREEN minimal Rust → REFACTOR → `cargo test` + full pytest per checkpoint.

---

### Task R1-0b: Remove browser UI

**Description:** Remove localhost web stack per owner decision: `web_server.py`, `web_state.py`, `web/`, `scrabble-web` entrypoint, `tests/test_web_api.py`; update `README.md` (no browser instructions).

**Acceptance criteria:**

- [x] No `python -m scrabble_engine.web_server` entry in active docs/README
- [x] `pyproject.toml` scripts exclude `scrabble-web`
- [x] Pytest collection no longer depends on web modules — `public_json.py` for `test_decision_trace`

**Verification (TDD):**

- [x] GREEN: removed `web/`, `web_server.py`, `web_state.py`, `test_web_api.py`
- [x] Gate: `python -m pytest --tb=line --override-ini addopts= -q` exit 0 — **252 passed**, 1 skipped (2026-10-17)

**Dependencies:** None (can run before R1-0)  
**Files:** `scrabble_engine/web_server.py`, `web_state.py`, `web/**`, `tests/test_web_api.py`, `README.md`, `pyproject.toml`  
**Scope:** M

---

### Task R1-0: Performance baseline (Python)

**Description:** Record champion 6×4 wall times (Python vs `SCRABBLE_NATIVE=1`) on a small fixed panel for SC-PERF-1 comparison later.

**Acceptance criteria:**

- [x] JSON artifact: 2-game smoke on `20261601+` with `total_wall_seconds`, `movegen_backend`, `git_revision` — python **37.972 s**, native **19.845 s**
- [x] Results md with commands copied verbatim — `R1-0_perf_baseline_results.md`
- [ ] Optional 10-game prefix — deferred

**Verification:**

- [x] `run_strength_panel.py --base-seed 20261601 --games 2` python + `SCRABBLE_NATIVE=1` native
- [x] No strength claim in prose

**Dependencies:** None  
**Files:** `AI_Vault/experiments/`, optional `scripts/bench_engine_backend.py`  
**Scope:** S

---

### Task R1-1: Crate layout and Rust test harness

**Description:** Organize `scrabble_native` modules (`game`, `rules`, …) and ensure `cargo test` runs in CI locally; document commands in spec.

**Acceptance criteria:**

- [x] `cargo test` exit 0 in `scrabble_native/` — `workspace_smoke` (2026-10-17)
- [x] Placeholder parity module — `scrabble_native/src/parity/mod.rs`; stubs `game.rs`, `rules.rs`

**Verification (TDD):**

- [x] GREEN: `tests/test_rust_engine_smoke.py` (`test_scrabble_native_importable`, `test_cargo_test_workspace_smoke`)

**Dependencies:** R1-0  
**Files:** `scrabble_native/src/**`, `scrabble_native/Cargo.toml`, `tests/test_rust_engine_smoke.py`  
**Scope:** S

---

### Checkpoint: Foundation entry

- [x] `cargo test` + full pytest exit 0 (2026-10-17)
- [x] Spec approved 2026-10-17 (`D-R1-2`)

---

### Task R1-2: Board, tiles, scoring parity

**Description:** Rust board representation and score computation match Python on shared fixtures.

**Acceptance criteria:**

- [x] `cargo test` covers score + place hooks — `opening_at_scores_four`, `hello_premiums_score_twenty_four`, board anchor tests
- [x] Pytest parity: ≥3 fixtures — opening, HELLO, blank, `sample_opening`, crowded greedy

**Verification (TDD):**

- [x] RED → GREEN: `tests/test_rust_board_parity.py` + `scrabble_native.score_placements` PyO3
- [x] Gate: `pytest tests/test_rust_board_parity.py tests/test_scoring.py` — **18 passed** (2026-10-17); full suite **257 passed**

**Dependencies:** R1-1  
**Files:** `scrabble_native/src/board.rs`, `score.rs`, `tests/test_rust_board_parity.py`  
**Scope:** M

---

### Task R1-3: Game rules parity (apply, pass, exchange, end)

**Description:** Port step semantics needed for search (not full tournament clock/challenge).

**Acceptance criteria:**

- [x] Rust can replay ≥5 turns from frozen `Game` JSON fixtures matching Python final scores/racks
- [x] Illegal move rejection matches Python

**Verification (TDD):**

- [x] RED → GREEN: `tests/test_rust_game_parity.py` (pass, playout, exchange, illegal play)
- [x] Gate: `pytest tests/test_rust_game_parity.py tests/test_game.py` — **13 passed** (2026-10-17)

**Dependencies:** R1-2  
**Files:** `scrabble_native/src/game.rs`, `scrabble_native/src/rules.rs`, `native_bridge.py`, `tests/test_rust_game_parity.py`  
**Scope:** M

---

### Checkpoint: Rules foundation

- [x] R1-2, R1-3 green; full pytest **264 passed**, 1 skipped (2026-10-17)

---

### Task R1-4: Lexicon load + trie parity

**Description:** Load ENABLE lexicon in Rust (file or serialized trie bytes) consistent with `Lexicon.cache_token()` semantics.

**Acceptance criteria:**

- [x] Word membership and cross-set inputs agree with Python on sample words — `trie_contains` PyO3
- [x] Trie reload when lexicon identity changes (B-004 style) — via `_ensure_trie` / `init_trie`

**Verification (TDD):**

- [x] GREEN: `tests/test_rust_lexicon_parity.py`
- [x] `cargo test` exit 0

**Dependencies:** R1-3  
**Files:** `scrabble_native/src/trie.rs`, `lib.rs`, `tests/test_rust_lexicon_parity.py`  
**Scope:** M

---

### Task R1-5: Full `generate_plays` parity

**Description:** Rust emits same move set and scores as Python `generate_plays` (not only max-score summary).

**Acceptance criteria:**

- [x] Max-score **count** and **max** parity on ENABLE fixtures — `tests/test_native_max_score.py` (EX-008 path)
- [x] Full sorted move-key parity — `list_plays` / `tests/test_rust_movegen_parity.py`

**Verification (TDD):**

- [x] `pytest tests/test_rust_movegen_parity.py tests/test_native_max_score.py -q` — **2026-10-17**

**Dependencies:** R1-4  
**Files:** `scrabble_native/src/movegen.rs`, `native_bridge.py` (expose API), tests  
**Scope:** M

---

### Task R1-6: Heuristic agent parity

**Description:** Rust `HeuristicAgent::choose` matches Python on fixed public views.

**Acceptance criteria:**

- [x] Same move on frozen opening fixture — `tests/test_rust_heuristic_parity.py` (Rust movegen + Python rank)

**Verification (TDD):**

- [x] GREEN: `tests/test_rust_heuristic_parity.py` — **2026-10-17**

**Dependencies:** R1-5  
**Files:** `scrabble_native/src/heuristic.rs`, tests  
**Scope:** S

---

### Task R1-7: Search depth-1 legacy rollout parity

**Description:** Champion kwargs (`6×4`, `max_score` reply, `legacy` utility, guard on) — same `choose` as Python on audit fixtures.

**Acceptance criteria:**

- [x] Champion kwargs smoke — `tests/test_rust_search_parity.py` (Rust movegen + Python rollout rank/trials)
- [x] Full `test_search_objective_audit.py` matrix — **deferred** (mocked `generate_plays`; rust path covered by `test_rust_search_parity.py` + R1-8 smoke)

**Verification (TDD):**

- [x] GREEN: `tests/test_rust_search_parity.py` — **2026-10-17**
- [x] Full suite **275 passed** — **2026-10-17**

**Dependencies:** R1-6  
**Files:** `scrabble_native/src/search.rs`, tests  
**Scope:** L → split if >5 files: **search core** then **sampling hooks**

---

### Checkpoint: Agent parity

- [x] R1-7 green on fixtures; full pytest exit 0 — **278 passed**, 1 skipped (2026-10-17 session 49)

---

### Task R1-8: Full-game choose smoke parity

**Description:** 2–4 complete games, same seeds, Python vs Rust `choose` every turn (or hash of move sequence).

**Acceptance criteria:**

- [x] Seed `20261601` first 12 turns identical — `tests/test_rust_full_game_parity.py`
- [x] Seeds `20261602` + crowded-opening replay — `tests/test_rust_full_game_parity.py` (2026-10-17)

**Verification (TDD):**

- [x] GREEN: smoke test — **2026-10-17**

**Dependencies:** R1-7  
**Files:** `tests/test_rust_full_game_parity.py`, `scripts/rust_parity_smoke.py`  
**Scope:** M

---

### Task R1-9: Exact endgame parity (≤6 tiles)

**Description:** Rust `solve_exact` matches Python on `test_endgame_oracle.py` witnesses.

**Acceptance criteria:**

- [ ] All oracle cases pass cross-language — **non-goal (Option B)**: keep Python `solve_exact` on rust path when eligible; document in spec
- [x] Timeout behavior: exact endgame stays Python before rust rollout (`SearchAgent.choose`)

**Verification (TDD):**

- [ ] `tests/test_rust_endgame_parity.py` — **not started**

**Dependencies:** R1-8  
**Files:** `scrabble_native/src/endgame.rs`, tests  
**Scope:** M

---

### Task R1-10: PyO3 `SearchAgent` + backend selection

**Description:** Python `agents.py` delegates `choose` to Rust; **`SCRABBLE_ENGINE=python`** opt-out for parity runs during migration.

**Acceptance criteria:**

- [x] `match_eval` records `search_backend` + `movegen_backend`
- [ ] **default = rust** per `D-R1-1` — **not promoted** (`SCRABBLE_ENGINE` default `python`)

**Verification (TDD):**

- [x] GREEN: `tests/test_search_backend_flag.py` — **2026-10-17**
- [x] `SCRABBLE_ENGINE=python` restores legacy path

**Dependencies:** R1-8 (R1-9 may parallel if endgame stays Python fallback initially)  
**Files:** `scrabble_engine/agents.py`, `scrabble_native/src/lib.rs`, `CHAMPION_REGISTRY.md`, tests  
**Scope:** M

---

### Task R1-11: `match_eval` rust backend path

**Description:** `play_series_recorded` can run full series with rust search; JSON shape identical to Python run on same seeds (2 games).

**Acceptance criteria:**

- [x] 2-game spreads match python vs rust (`seed=20261650`, exact off)
- [x] `run_strength_panel.py` passes `--search-engine` / `--native-movegen` — **2026-10-17**

**Verification (TDD):**

- [x] GREEN: `tests/test_match_eval_rust_backend.py` — **2026-10-17**

**Dependencies:** R1-10  
**Files:** `scrabble_engine/match_eval.py`, tests  
**Scope:** M

---

### Checkpoint: Integration

- [x] Full `python -m pytest --tb=line --override-ini addopts= -q` exit 0 — **278 passed**, 1 skipped (2026-10-17)
- [x] 2-game JSON parity evidence checked — `tests/test_match_eval_rust_backend.py`

---

### Task R1-12: SC-PERF-1 panel artifact

**Description:** 40-game champion panel rust vs Python baseline from R1-0; results md only (no strength claim).

**Acceptance criteria:**

- [x] Wall time ratio recorded; SC-PERF-1 **miss** (ratio **1.023**, target ≤0.50) — `R1-12_sc_perf_1_results.md`
- [x] `git_revision`, seeds, kwargs in JSON — `R1-12_*_40games.json`

**Verification:**

- [x] Commands in results md; reproducible — `AI_Vault/experiments/R1-12_sc_perf_1_results.md` (2026-10-17)

**Dependencies:** R1-11, R1-0  
**Files:** `AI_Vault/experiments/R1-*`, script optional  
**Scope:** S

---

### Task R1-13: Champion kwargs matrix (sampling + guard)

**Description:** Parity for `pair_trial_samples`, `isolated_trial_sampling`, `reject_score_sacrifice_override` on small seeds.

**Acceptance criteria:**

- [x] Matrix documented — `tests/test_rust_search_kwargs_matrix.py` (non-champion kwargs → Python path)

**Verification (TDD):**

- [x] GREEN: matrix test — **2026-10-17**

**Dependencies:** R1-11  
**Files:** `tests/test_rust_search_kwargs_matrix.py`  
**Scope:** M

---

## R1-P — Hot-path Rust port (performance)

**Plan:** [`plan.md`](plan.md) § **R1-P**  
**Why:** R1-12 showed **no wall win** — rust path only swapped root `list_plays`; **~24 reply max-score gens/choose** and **exact endgame** stayed Python (`R1-12_sc_perf_1_results.md`, `profile_EX-027_*`).

**Order:** R1-14 → R1-15 → (R1-16 ∥ R1-17 after 15) → R1-18 → R1-19 → R1-20.

---

### Task R1-14: PERF-0 hot-path attribution

**Description:** Quantify champion `choose` wall split (root movegen, reply max-score, exact solver, equity/guard) on 3 fixtures + one 2-game panel row; baseline for R1-P slices.

**Acceptance criteria:**

- [ ] Artifact md + JSON under `AI_Vault/experiments/R1-14_*` with `reply_fraction`, `exact_seconds`, `root_gen_seconds` (or equivalent)
- [ ] Commands verbatim; `git_revision` recorded
- [ ] Confirms reply dominates (expect >70% rollout on crowded fixture)

**Verification:**

- [ ] Reuse or extend `scripts/profile_search_three_positions.py` / `SearchStats` fields
- [ ] No strength claims in prose

**Dependencies:** R1-12 (context)  
**Files:** `scripts/`, `AI_Vault/experiments/`  
**Scope:** S

---

### Task R1-15: Wire production to Rust `search_choose`

**Description:** Replace `native_bridge.native_search_choose` Python trial loop with `scrabble_native.search_choose` (already implements depth-1 legacy + max_score reply in `search.rs`).

**Acceptance criteria:**

- [ ] `SearchAgent` rust-eligible path calls PyO3 `search_choose` once per `choose` (move + RNG state round-trip)
- [ ] Parity: `tests/test_rust_search_parity.py`, `tests/test_rust_full_game_parity.py` green
- [ ] PERF-0 crowded fixture: rust path `opponent_reply_max_score_calls` attributed to Rust (Python reply count → 0 on that path)

**Verification (TDD):**

- [ ] Full pytest + `cargo test` exit 0
- [ ] Optional: crowded micro-bench wall ↓ vs pre-wire (document % in session checkpoint)

**Dependencies:** R1-14 (recommended), R1-7, R1-8  
**Files:** `scrabble_engine/native_bridge.py`, `scrabble_engine/agents.py`, `scrabble_native/src/lib.rs`  
**Scope:** M

---

### Checkpoint: Rust rollout wired

- [ ] R1-15 green; R1-8 smoke seeds unchanged
- [ ] PERF-0 shows reply work off Python for rust-eligible `choose`

---

### Task R1-16: Remove duplicate root movegen on exact path

**Description:** When `solve_exact` runs, avoid extra Python `generate_plays` / Rust `list_plays` before rust search unless needed for stats; document behavior.

**Acceptance criteria:**

- [ ] No double full root enumeration on exact-eligible plies that fall through to rollout
- [ ] `SearchStats` still populated or explicitly deprecated fields documented
- [ ] Parity tests green (including endgame witness if any)

**Verification:**

- [ ] pytest `tests/test_endgame_oracle.py` + rust smoke unchanged

**Dependencies:** R1-15  
**Files:** `scrabble_engine/agents.py`, tests  
**Scope:** S

---

### Task R1-17: Exact endgame — port or close Option B

**Description:** Either port `solve_exact` to `scrabble_native/src/endgame.rs` with `tests/test_rust_endgame_parity.py`, **or** owner-accept Option B and add perf benchmark row noting Python exact on rust path.

**Acceptance criteria:**

- [ ] **Path A:** oracle cases pass cross-language  
- [ ] **Path B:** spec + `DECISION_LOG` note; `test_search_backend_flag` documents exact stays Python

**Verification:**

- [ ] TDD per chosen path; full pytest green

**Dependencies:** R1-15  
**Files:** `scrabble_native/src/endgame.rs` or docs only  
**Scope:** M (A) / S (B)

---

### Task R1-18: Unified native reply when `SCRABBLE_ENGINE=rust`

**Description:** Champion reply max-score uses Rust movegen whenever rust search is active (implicit native or documented panel flags); align `run_strength_panel` / `match_eval` `movegen_backend` reporting.

**Acceptance criteria:**

- [ ] `generate_plays_max_score` (or rollout-only callers) use native when `rust_engine_enabled()` without requiring separate `SCRABBLE_NATIVE=1` for champion panels
- [ ] README + `run_strength_panel` help text updated
- [ ] 2-game panel: `movegen_backend=native` when `--search-engine rust`

**Verification:**

- [ ] `tests/test_run_strength_panel.py` env expectations
- [ ] 2-game wall documented vs R1-0 python 2-game row (not strength claim)

**Dependencies:** R1-15  
**Files:** `scrabble_engine/moves.py`, `scrabble_engine/agents.py`, `scripts/run_strength_panel.py`  
**Scope:** M

---

### Task R1-19: SC-PERF-1 re-run

**Description:** 40-game champion panel at `base_seed=20261601` with R1-P wiring; compare to **R1-12 python baseline** (`3138.013` s total_wall).

**Acceptance criteria:**

- [ ] `AI_Vault/experiments/R1-19_*.{json,md}` with ratio rust/python
- [ ] Pass if ratio ≤ **0.50** else document miss + next slice (no strength claim)
- [ ] Spreads still match python backend on 2-game spot-check

**Verification:**

- [ ] Verbatim commands in results md; `git_revision` in JSON

**Dependencies:** R1-15, R1-18; R1-17 if exact-on panel  
**Files:** `AI_Vault/experiments/`  
**Scope:** S (script) + long wall clock

---

### Task R1-20: D-R1-1 promotion gate

**Description:** If R1-19 passes SC-PERF-1 + parity gates, flip default `SCRABBLE_ENGINE` to rust and log vault adoption.

**Acceptance criteria:**

- [ ] `DECISION_LOG`, `CHAMPION_REGISTRY`, `CURRENT_STATE.md` updated
- [ ] Test: default backend rust; `SCRABBLE_ENGINE=python` opt-out passes dual-run tests

**Verification:**

- [ ] Full pytest + `cargo test`; loop exit report if R1 initiative closes

**Dependencies:** R1-19 pass; owner sign-off  
**Files:** `scrabble_engine/agents.py`, vault, tests  
**Scope:** M

---

### Checkpoint: R1 complete

- [x] R1-12 artifact recorded (SC-PERF-1 **miss** documented)
- [ ] R1-19 pass **or** explicit owner deferral of perf target
- [ ] `D-R1-1` backend adoption in `DECISION_LOG` (only if R1-19 pass)
- [ ] Full pytest + `cargo test` green with **default Rust** backend (post-promotion)
- [ ] Loop exit report per `tasks/loop-exit-report-template.md` if initiative closes

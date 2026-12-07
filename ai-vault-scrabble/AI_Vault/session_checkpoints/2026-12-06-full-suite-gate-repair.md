---
title: Full-suite gate repair route
audience: agent
agent_load: default
---

# 2026-12-06 full-suite gate repair

## Route

- LOOP `NWL23-MACONDO-ELITE` / `REPLACE_STUB_BENCHMARK_HARNESS` / `ACTIVE`
- next `INSPECT_AND_WIRE_REAL_MOVES_PER_SEC_AND_MATCHED_WIN_RATE`
- Correctness gate **green**. Next is inspect/replace the real benchmark harness before performance cycles.
- Engine cwd `mitsake/`. No champion/default change. No NASPA. No NWL23 cloud transfer. No commit of the dirty repair worktree.

## M952 retirement

M952 is `RETIRED_STOP`. Seed **20298111** failed before any game or Macondo helper call (`TypeError` on `search_depth2_symmetric_root_support` in `play_search_vs_macondo`). Block **20298111-20298150** is retired. No retry, replacement, or outcome analysis. Diagnosis: `experiments/M-952/integrity_stop_diagnosis.md`. This is not a strength or thinking-time result.

## Verified test / benchmark state (prior recorded gates; not re-run this session)

From `RESEARCH_LOG.md` and checkpoints (this session did not run the full suite, benchmark, panel, or match):

- 2026-12-06 M952 local-correctness cycle (reverted): focused M952 tests passed; full pytest **18 failed, 1493 passed, 1 skipped**; `benchmarks/benchmark.py` stub `Moves/Sec: 0`, `Win Rate: 0.0%`.
- 2026-12-05 Macondo data-path bind (reverted): focused helper **24 passed**; full pytest **19 failed, 1,491 passed, 1 skipped**; same stub zeros.
- 2026-12-05 shadow interval geometry cache (reverted): focused Rust **7/7**; full pytest **19 failed, 1490 passed, 1 skipped**; stub zeros.

Recurring full-suite categories recorded there: EX-223 message assertions; M387 `endgame_mode` fixtures; M745 oracle; M842 preflight; M862 float; M863 work count; dashboard UTF-8 decode; Rust depth-two parity/telemetry; (M952 root-count on the 2026-12-05 runs).

## This session (docs only)

Normalized `tasks/todo.md` mixed encoding: greedy UTF-8, lone invalid bytes as Windows-1252. Three conversions, **zero** U+FFFD.

| Metric | Value |
| --- | --- |
| Input bytes | 92053 |
| Strict UTF-8 before | FAIL at offset 70511 (`0xD7`, invalid continuation) |
| Conversions | offset 70511 `0xD7` → `×` U+00D7; 70833 `0x96` → `–` U+2013; 71122 `0xD7` → `×` U+00D7 |
| Encoding-only output | 92057 UTF-8 bytes, 92041 characters, 0 replacements |
| File after LOOP/M952 route text | 92021 UTF-8 bytes, 92005 characters, 0 replacements |
| Strict UTF-8 after | PASS |

`AGENT_CURRENT.md` already named this checkpoint and the baseline full-test-gate route; left as-is.

Focused pytest only: `mitsake/.venv` `python -m pytest tests/test_ops_dashboard_state.py -q --tb=short` → **exit 1**; **3 passed, 1 failed**. Failure is `test_parse_tasks_active_loop_phase` asserting `phase == "S-EVALUATION-UTILITY"` vs `BASELINE_FULL_TEST_GATE_REPAIR`. UTF-8 decode of `tasks/todo.md` succeeded. Tests were not weakened.

## 2026-12-06 dashboard phase assertion

`test_parse_tasks_active_loop_phase` no longer hard-codes `S-EVALUATION-UTILITY`. It reads `tasks/todo.md` as UTF-8, parses the LOOP line, and asserts `phase` equals the documented phase in `AGENT_CURRENT.md` (`**LOOP:** \`initiative\` / \`phase\` / \`status\``). Live `next` is still required; `parse_tasks` next-row == 1 only when status is ACTIVE and `next` is an `M-` id. An inline fixture uses that same documented phase plus `## Phase documented (ACTIVE)` / `### Task M-1` so `parse_tasks` still marks LOOP next. Parser in `scripts/ops_dashboard/state.py` unchanged. LOOP/todo route unchanged.

Focused pytest: `mitsake/.venv` `python -m pytest tests/test_ops_dashboard_state.py --tb=short` → **exit 0**; **4 passed in 1.50s**.

## 2026-12-06 M862 exact values and M863 work counts

Focused repair only; no frozen artifacts, seeds, defaults, or other failure families.

- **M862:** `srmcts` still eliminates and selects from float empirical sums. Reported `SearchResult.action_values` is `exact_action_values(means)` via `Fraction(str(value))` so 0.2 is 1/5, not `0.2000000000000001` from running `+=`. Types remain `tuple[float, ...]`.
- **M863:** `run_stream` counts every consumed outcome window (control: 40×3×2; treatment: 20×3+60 per root). `work_counts` reads those counters; it no longer sums selected-arm `evaluation_indices` (80) or uses a test-only multiplier. Added `test_control_work_counts_every_policy_sample_not_selected_arm_only`.

Command: `mitsake/.venv` `python -m pytest tests/test_m862_srmcts.py tests/test_m863_frozen_eval.py --tb=short` → **exit 0**; **9 passed in 0.33s**.

Caveat: `action_values_estimate` in the M862 runner now stores oracle max-min of `tape.means`, not sample means. M863 `StreamResult.jsonable` includes the new call counters; existing frozen JSON was not rewritten.

## 2026-12-06 correctness gate green (recorded, not re-run this docs session)

Full suite from `mitsake/`: `.\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q` → **1514 passed, 1 skipped, 814.16s**.

Root `python3 benchmarks/benchmark.py` → **Moves/Sec 0**, **Win Rate 0.0%**, **Win Rate vs Baseline/Macondo 0.0%**. File is a hard-coded stub; confirmed not a real measurement.

Focused (prior session, not re-run here): M795 family **18 passed**; related **4 passed**; Rust telemetry targeted **10 pytest + 2 cargo** passed.

This is **not** an improvement/strength experiment. No commit. Preserve every dirty code/test change.

## Next

Inspect and replace `benchmarks/benchmark.py` so AGENTS.md cycles get real **Moves/Sec** and a **matched win-rate** (Macondo or frozen champion vs heuristic). Do not start performance cycles, panels, or matches until that harness exists. Do not treat stub zeros as improvement.

## Benchmark inventory (read-only, 2026-12-06)

### Stub (what AGENTS.md currently calls)

| Path | Role | Metrics today |
| --- | --- | --- |
| `benchmarks/benchmark.py` | Root cycle gate | Hard-coded `Moves/Sec=0`, `Win Rate=0.0%`, JSON `Win Rate vs. Baseline/Macondo` |

### Moves/Sec candidates (throughput, not win-rate)

| Path | Inputs | What it measures | Constraints |
| --- | --- | --- | --- |
| `mitsake/scripts/benchmark_native_reply.py` | ENABLE1 `mitsake/lexicons/enable1.txt`; opening `ai-vault-scrabble/AI_Vault/experiments/sample_opening.json`; `SCRABBLE_NATIVE` | 20× `generate_plays_max_score` after one greedy ply; gens/s | ENABLE1 reply microbench, not NWL23 match |
| `mitsake/scripts/profile_movegen_primitives.py` | default lexicon + same sample opening; native `best_play` / `max_play_score` | ms/call (200 reps) | Native extension required |
| `mitsake/scrabble_engine/search_benchmark.py` | `--lexicon` default `lexicons/nwl23.txt`; `--opening` default `AI_Vault/experiments/sample_opening.json` (cwd-sensitive); candidates×trials | greedy/search wall_seconds + `root_legal_moves` | Position bench; not games/s or win-rate |
| `mitsake/scripts/ex250_movegen_context_microbench.py`, `ex251_movegen_context_eligible_microbench.py`, `m346_shadow_movegen_benchmark.py`, `m577_cooperative_movegen_microbench.py` | experiment-specific | local movegen throughput | Not the AGENTS.md contract |

Closest **Moves/Sec** mapping: legal-play generations per second from `benchmark_native_reply.py` (`gens_per_s`) or `root_legal_moves / wall_seconds` from `search_benchmark.py` on a frozen opening. Prefer native + documented lexicon; do not mix ENABLE1 and NWL23 in one number.

### Matched win-rate candidates

| Path | Opponent | Inputs / flags | Outputs | Constraints |
| --- | --- | --- | --- | --- |
| `mitsake/scripts/run_strength_panel.py` → `python -m scrabble_engine.match_eval` | frozen **search vs heuristic** (6×4, max_score reply, legacy rollout, depth 1) | `--base-seed` required; `--games` default 40; `--search-engine python\|rust`; `--native-movegen`; `--lexicon` optional (engine NWL23 default); `--json-out` | `score_rate`, `mean_spread`, 95% CI via `scrabble_engine/benchmark.py` | `validate_panel_seeds`; **forbidden seeds** in `docs/plan/benchmark-seeds.md`; P0 held-out `20261601`×40 ENABLE is already used — new claims need a fresh registered block |
| `mitsake/scrabble_engine/match_eval.py` | any `--agent-a` / `--agent-b` | `--seed` (game i = seed+i, seat swap); `--overwrite` required to replace JSON | per-game records + summary | Default seed `20261010` is **forbidden** for claims |
| `mitsake/scripts/ex043_macondo_panel.py` | pinned Macondo CGP (`--macondo-opponent`) | `--macondo-dir` default repo `.tools/macondo-v0.13.8`; `--json-out` required; NWL23 + local KLV2; no NWL23 cloud copy | match JSON + spread | Needs local Macondo + lexicon rights; long wall; not a stub fill-in for 40 heuristic games |
| `mitsake/scripts/ex042_macondo_panel.py` | Macondo HASTY | ENABLE1 + `macondo.exe` + `cgp_hasty_move.lua` | match JSON | ENABLE ladder **non-transferable** to NWL23 (`D-NWL23-SUPERSEDE`) |
| `mitsake/scripts/s4_macondo_climb.py` | ladder rungs | `--experiment-id`, `--base-seed`, `--json-out` | prefix gate class | Ladder protocol, not AGENTS.md stub |

Protocol: `ai-vault-scrabble/AI_Vault/BENCHMARK_PROTOCOL.md`. Opponents: `docs/plan/benchmark-opponents.md`. Seed registry: `docs/plan/benchmark-seeds.md`.

### Concrete next implementation brief (do not implement this session)

1. Keep `benchmarks/benchmark.py` as the AGENTS.md entrypoint. Replace the constants with two subprocesses from `mitsake/.venv`: (a) **Moves/Sec** from a frozen opening + native `generate_plays` / `generate_plays_max_score` count÷wall (warmup then timed), lexicon path recorded; (b) **Win Rate** = `score_rate` from a **short** `run_strength_panel.py` / `match_eval` search-vs-heuristic series on a **newly registered** seed block (not forbidden, not P0 reuse), same 6×4 champion flags, `--search-engine rust` if native is the live path. Map `Win Rate vs. Baseline/Macondo` only if a Macondo helper is present; otherwise print heuristic `score_rate` and a field that says Macondo was skipped — never invent 0.0% as a Macondo result.
2. Print the same three lines AGENTS.md parses (`Moves/Sec`, `Win Rate`, JSON). Write artifact JSON under `ai-vault-scrabble/AI_Vault/experiments/` with git rev, lexicon, engine, seeds, wall. Refuse overwrite without `--overwrite`.
3. Do not change champion defaults, seeds in `CONSTRAINTS.md` P0, or engine code. Do not run the panel while wiring. Gate: pytest stays green; stub zeros must disappear only when both legs actually ran.

# Implementer brief — M-960 M752 16-vs-4 broader cohort (prereg + gated runner)

Director frozen protocol. Execute this brief exactly. **Do not ask the owner.** Safest reversible option if conflicted.

## Goal

Create the **next concrete artifact only**: a **prospective preregistration** plus a **gated runner** for a broader **fixed public** cohort comparing **already opt-in** M752 **16 workers vs 4 workers**.

**This session must not invoke the experiment or collect search/timing data.** Do not pass `--execute`. Do not call `SearchAgent.choose` except inside runner functions that are **not** entered this session. `--validate-only` may run only if it cannot search, generate full games, or write result JSONL.

## Live route (do not override)

- `TASK.md`, `ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md`, `docs/plan/mitsake-integration-efficiency-gap-matrix.md`
- Diagnostic only. **No candidate selected.** No games, Macondo, `benchmarks/benchmark.py`, paired_engine_benchmark, official seed reservation. **20299175 unused.**
- M-752 four-root prereg/results are **historical**. M-917 is **4-vs-5 on cloud** — **not** this question; do not reuse its worker pair, seeds, Linux `.so` freeze, or `validate_panel_seeds` on fixture seeds.

## Reusable components (copy patterns; do not mutate frozen scripts)

- `mitsake/scripts/m752_parallel_worker_bench.py` — `fixture_game` (Game.new + 4 greedy plies), `run_arm` SearchAgent kwargs, wall `perf_counter`, CPU `process_time`, `MITSAKE_SEARCH_PARALLEL_WORKERS`, rust engine, telemetry fields.
- `mitsake/scripts/m917_parallel_worker_cloud_profile.py` — host metadata, sha256 freeze helper, legal_move, JSON report shape. **Do not** copy 4-vs-5, 12-seed list, `validate_panel_seeds`, or `libscrabble_native.so`.
- `mitsake/scripts/m959_symmetric_root_support_screen.py` — `--execute` / `--validate-only` CLI pattern (default: neither means print help / refuse).
- Bootstrap CI style from `ai-vault-scrabble/AI_Vault/session_checkpoints/2026-12-07-bag-empty-id-exact-preregistration.md` (`B=10000`, `random.Random(0)`). Do not copy that screen’s states or APIs.

**Do not edit:** `m752_parallel_worker_bench.py`, M-752/M-917 artifacts, engine/Rust/Python search defaults, champion registry, `docs/plan/benchmark-seeds.md`, `CONSTRAINTS.md`, bulk `TASK.md` narrative, unrelated docs.

## Frozen protocol (write these numbers into the prereg; do not retune later)

**ID:** M-960  
**Question:** On 20 **new** local NWL23 public positions (not the retired M752 four roots), does requesting **16** native parallel-rollout workers reduce **decision wall** versus **4** workers at **matched work**, with **legal-action identity** and recorded **CPU**?

**Classification:** fixed-public-position throughput/CPU diagnostic. Not strength, not keep/revert, not champion, not Macondo.

### Cohort

- **n = 20** independent positions (broader than M752 n=4).
- **Local-only generation:** `Game.new(lexicon, seed=s)` then **exactly 4** `GreedyAgent` applies (same as M752 `fixture_game`). NWL23 via `get_cached_lexicon` on `mitsake/lexicons/nwl23.txt`. Require word count **196601** else FAIL closed.
- **Fixture seeds (local, not official):** `96000101`–`96000120` inclusive. Independent unit = generated position.
- **Forbidden reuse:** `7520001`–`7520004` (retired M752). Also do not use `91700101`–`91700112` or any official Macondo/benchmark seed including **20299175** and retired blocks named in TASK.
- Do **not** reconstruct M951/M794 traces. Do **not** write boards, racks, words, or action notation into artifacts (booleans + hashes + metrics only). Runner may compute `notation` in memory for equality checks; **do not persist** move text.
- Eligibility after generation (else skip-and-FAIL closed, no substitution): bag remaining > 0; side-to-move rack nonempty; `generate_plays` legal root count ≥ 12; not bag-empty exact.

### Arms (one knob: worker request)

Shared SearchAgent (identical to M752 bench): `SCRABBLE_ENGINE=rust`; `candidates=12`; `trials=8`; `rollout_depth=2`; `rollout_depth_ms_cap=6000.0`; `exact_endgame=False`; `candidate_pool="equity_score_union"`; `search_parallel_rollouts=True`; `search_parallel_root_policy="legacy_fixed"`; diagnostic search RNG per position `seed ^ 0x752` (same as M752 `run_arm`). Fresh Game clone + agent per call.

| Arm | `MITSAKE_SEARCH_PARALLEL_WORKERS` |
| --- | --- |
| Control A | `4` (matches unset default) |
| Treatment B | `16` |

Host **logical CPUs ≥ 16** required before any timed arm (`psutil.cpu_count(logical=True)`). Else FAIL closed.

### Matching / alternation / repeats

- **Repeats:** `N_REPEATS = 5` paired AB/BA per position.
- Even `repeat_index`: A then B. Odd: B then A.
- Warmup (untimed, discarded): lexicon + `_ensure_trie` + one untimed A and B on **position 0 only**. Flag `warmup=true`; exclude from medians.
- Total timed calls if complete: **20 × 5 × 2 = 200**.
- Independent analysis unit: **position** (n=20). Repeats only stabilize per-position medians (avoid pseudoreplication in the CI).

### Clocks and work

- **Wall:** `time.perf_counter` around `choose` only (exclude generation).
- **CPU:** `time.process_time` **and** `psutil.Process().cpu_times()` user+system delta (thread-including process CPU). Record both. Do not use helper-watchdog or Macondo CPU.
- Work telemetry: `observed_worker_slots` (`len(stats.parallel_worker_jobs)`), `full_trials`, `fallback_trials`, `candidate_visits`, `cap_hit`, RSS after decision.
- **Action/work parity (integrity):** both arms legal (`apply` on clone); **same selected action** within each timed pair (in-memory equality, not persisted text); **equal** `full_trials` and `fallback_trials` within pair; **no** `cap_hit` on either arm; observed slots **4** vs **16**. Missing field ≠ pass.

### Uncertainty (frozen before data)

- Per position: median wall and CPU over 5 repeats per arm.
- **Primary:** geometric mean of 20 position-median **speedups** `wall_4 / wall_16` ( >1 ⇒ 16 faster). Two-sided bootstrap **95% CI**, `B=10000`, `random.Random(0)`, resample **positions**.
- **Secondary:** same for CPU (`process_time` primary CPU series; psutil series reported).
- Also report treatment/control geomean wall ratio `wall_16/wall_4` for comparability with other screens.
- Non-positive wall/CPU → API failure, stop; do not substitute.

### Stop / falsification / claims

**Integrity INVALID (stop remaining timed arms; keep partial JSONL; no retune):** any illegal action; action mismatch; work mismatch; cap hit; worker-slot mismatch; host CPUs < 16; lexicon word count ≠ 196601; fixture seed in forbidden set; official seed used; incomplete 200 if a non-integrity crash occurs after start.

**Throughput support (diagnostic only; not promotion):**

1. Integrity holds on all 200 timed calls.
2. Primary geomean speedup **≥ 1.50** (M752 four-root practical threshold).
3. Bootstrap 95% CI **lower bound > 1.00**.
4. Worst-position median speedup **≥ 1.00**.

**Else:** `THROUGHPUT_NOT_SUPPORTED` on this cohort (still not a strength result). Do not retune workers, trials, candidates, or seeds after seeing results. Do not change criteria.

**Cannot claim:** Macondo win rate, champion/default change, whole-game thinking time, that 16 should become default. Passing only supports **further separately preregistered** work.

**Hard runtime:** 240 s wall per timed `choose`; 14_400 s aggregate timed+warmup. Exceed → INVALID.

### Hardware / source hashes (record at validate-only and at execute; do not execute now)

Record: `git rev-parse HEAD`; dirty flag only (never reset/clean/stash); `platform.platform()`; logical/physical CPU; `os.cpu_count()`; total RAM; SHA-256 of:

- this prereg
- new runner
- `mitsake/scripts/m752_parallel_worker_bench.py` (reference, unmodified)
- `mitsake/scrabble_engine/agents.py`
- `mitsake/scrabble_engine/native_bridge.py`
- `mitsake/scrabble_native/src/search.rs`
- installed native `.pyd` if present (`mitsake/.venv/Lib/site-packages/scrabble_native/scrabble_native.cp313-win_amd64.pyd` or glob); **do not** require Linux `.so`
- lexicon file hash (file stays local; do not copy NWL23 off-host)

## Files to create

1. **Prereg (required):** `ai-vault-scrabble/AI_Vault/session_checkpoints/2026-12-10-m752-16vs4-broader-cohort-preregistration.md`  
   Frontmatter: `audience: agent`, `agent_load: default`, `date: 2026-12-10`. Include every frozen item above plus explicit bans (games/Macondo/benchmark.py/official seeds/M917 4-vs-5/reuse of 7520001–7520004). State **not invoked**.

2. **Runner (required if no remaining ambiguity):** `mitsake/scripts/m960_m752_16vs4_broader_cohort_profile.py`  
   - CLI: `--validate-only` (hashes + host + seed-exclusion checks; **no** `choose`; **no** result write) and `--execute` (full profile). If neither flag: exit 2, print that execute is refused.  
   - Default output dir: `ai-vault-scrabble/AI_Vault/session_checkpoints/` JSONL/JSON names matching prereg; create only on `--execute`.  
   - Must refuse `--execute` if `--validate-only` also set.  
   - **You must not run `--execute`.**

3. **Optional focused test:** `mitsake/tests/test_m960_m752_16vs4_broader_cohort_profile.py` — seed list length 20, disjoint from 7520001–7520004, CLI refuse without flags, `validate_only` does not call `choose` (monkeypatch). Do **not** run full pytest suite. Focused test OK.

4. **Routing (minimal):** In `ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md`, add the prereg path under **named evidence**. Do **not** mark LOOP DONE. Do **not** rewrite TASK.md. Do **not** append RESEARCH_LOG (no measurement).

5. **Do not commit. Do not `git add -A`. Do not `git reset`.**

## If blocked

If a runner cannot be implemented without inventing a protocol knob not listed above, **write the prereg only** and report the **exact missing dependency** in the prereg and your final message. Do not guess a new cohort, worker pair, or seed block.

## Return

List files written, confirm `--execute` was not run, confirm official seed 20299175 untouched, and SHA-256 of the prereg file if computed.

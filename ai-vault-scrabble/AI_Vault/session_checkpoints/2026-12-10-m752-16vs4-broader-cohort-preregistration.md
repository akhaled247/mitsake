---
title: M-960 M752 16-vs-4 broader cohort preregistration
audience: agent
agent_load: default
date: 2026-12-10
---

# M-960 — M752 16-worker vs 4-worker broader frozen cohort (preregistered; not invoked)

Written **before** any timed arm, SearchAgent decision, result JSONL, or criterion change. **Not invoked.** `--execute` is refused in this authoring cycle. Diagnostic only. LOOP `NWL23-MACONDO-ELITE` / `POST_M959_DISTINCT_CANDIDATE` / `M958_M959_RETIRED_STOP` stays **ACTIVE**. Next unused official seed remains **20299175** (untouched; not reserved).

Classification: **fixed-public-position throughput/CPU diagnostic**. Not strength, not keep/revert, not champion, not Macondo, not whole-game thinking time.

## Question

On 20 **new** local NWL23 public positions (not the retired M752 four roots), does requesting **16** native parallel-rollout workers reduce **decision wall** versus **4** workers at **matched work**, with **legal-action identity** and recorded **CPU**?

## Explicit bans

- No games, no Macondo panel, no `benchmarks/benchmark.py`, no `paired_engine_benchmark.py`.
- No official seed reservation or use, including **20299175** and retired/consumed blocks named in `TASK.md` (M-958 `20299095–20299134`, M-959 `20299135–20299174` `RETIRED_STOP`, `20298935–20298974` `INVOKED_RETIRED`).
- Do **not** reuse M752 fixture seeds `7520001–7520004`.
- Do **not** reuse M917: worker pair 4-vs-5, seeds `91700101–91700112`, Linux `.so` freeze, or `validate_panel_seeds` on fixture seeds.
- Do **not** reconstruct M951/M794 traces.
- Do **not** persist boards, racks, words, or action notation (booleans + hashes + metrics only).
- Do **not** change engine behavior, SearchAgent defaults, champion registry, or `docs/plan/benchmark-seeds.md`.
- Do **not** retune workers, trials, candidates, cohort, or seeds after seeing results. Do not change criteria.

## Frozen protocol

**ID:** M-960

### Cohort

- **n = 20** independent positions (broader than M752 n=4). Independent analysis unit = **position**.
- **Local-only generation:** `Game.new(lexicon, seed=s)` then **exactly 4** `GreedyAgent` applies (same as M752 `fixture_game`). NWL23 via `get_cached_lexicon` on `mitsake/lexicons/nwl23.txt`. Require word count **196601** else FAIL closed.
- **Fixture seeds (local, not official):** `96000101`–`96000120` inclusive.
- Eligibility after generation (else skip-and-FAIL closed, **no substitution**): bag remaining > 0; side-to-move rack nonempty; `generate_plays` legal root count ≥ 12; not bag-empty exact.

### Arms (one knob: worker request)

Shared SearchAgent (identical to M752 bench): `SCRABBLE_ENGINE=rust`; `candidates=12`; `trials=8`; `rollout_depth=2`; `rollout_depth_ms_cap=6000.0`; `exact_endgame=False`; `candidate_pool="equity_score_union"`; `search_parallel_rollouts=True`; `search_parallel_root_policy="legacy_fixed"`; diagnostic search RNG per position `seed ^ 0x752`. Fresh Game clone + agent per call.

| Arm | `MITSAKE_SEARCH_PARALLEL_WORKERS` |
| --- | --- |
| Control A | `4` (matches unset default) |
| Treatment B | `16` |

Host **logical CPUs ≥ 16** required before any timed arm (`psutil.cpu_count(logical=True)`). Else FAIL closed.

### Matching / alternation / repeats

- **Repeats:** `N_REPEATS = 5` paired AB/BA per position.
- Even `repeat_index`: A then B. Odd: B then A.
- Warmup (untimed, discarded from medians): lexicon + `_ensure_trie` + one untimed A and B on **position 0 only**. Flag `warmup=true`.
- Total timed calls if complete: **20 × 5 × 2 = 200**.
- Repeats only stabilize per-position medians (avoid pseudoreplication in the CI).

### Clocks and work

- **Wall:** `time.perf_counter` around `choose` only (exclude generation).
- **CPU:** `time.process_time` **and** `psutil.Process().cpu_times()` user+system delta (thread-including process CPU). Record both. Do not use helper-watchdog or Macondo CPU.
- Work telemetry: `observed_worker_slots` (`len(stats.parallel_worker_jobs)`), `full_trials`, `fallback_trials`, `candidate_visits`, `cap_hit`, RSS after decision.
- **Action/work parity (integrity):** both arms legal (`apply` on clone); **same selected action** within each timed pair (in-memory equality / notation used only in RAM; not persisted as text); **equal** `full_trials` and `fallback_trials` within pair; **no** `cap_hit` on either arm; observed slots **4** vs **16**. Missing field ≠ pass.

### Uncertainty (frozen before data)

- Per position: median wall and CPU over 5 repeats per arm.
- **Primary:** geometric mean of 20 position-median **speedups** `wall_4 / wall_16` ( >1 ⇒ 16 faster). Two-sided bootstrap **95% CI**, `B=10000`, `random.Random(0)`, resample **positions**.
- **Secondary:** same for CPU (`process_time` primary CPU series; psutil series reported).
- Also report treatment/control geomean wall ratio `wall_16/wall_4`.
- Non-positive wall/CPU → API failure, stop; do not substitute.

### Stop / falsification / claims

**Integrity INVALID (stop remaining timed arms; keep partial JSONL; no retune):** any illegal action; action mismatch; work mismatch; cap hit; worker-slot mismatch; host CPUs < 16; lexicon word count ≠ 196601; fixture seed in forbidden set; official seed used; incomplete 200 if a non-integrity crash occurs after start.

**Throughput support (diagnostic only; not promotion):**

1. Integrity holds on all 200 timed calls.
2. Primary geomean speedup **≥ 1.50** (M752 four-root practical threshold).
3. Bootstrap 95% CI **lower bound > 1.00**.
4. Worst-position median speedup **≥ 1.00**.

**Else:** `THROUGHPUT_NOT_SUPPORTED` on this cohort (still not a strength result).

**Cannot claim:** Macondo win rate, champion/default change, whole-game thinking time, that 16 should become default. Passing only supports **further separately preregistered** work.

**Hard runtime:** 240 s wall per timed `choose`; 14_400 s aggregate timed+warmup. Exceed → INVALID.

## Hardware / source hashes (record at validate-only and at execute)

Record: `git rev-parse HEAD`; dirty flag only (never reset/clean/stash); `platform.platform()`; logical/physical CPU; `os.cpu_count()`; total RAM; SHA-256 of:

- this prereg
- runner `mitsake/scripts/m960_m752_16vs4_broader_cohort_profile.py`
- `mitsake/scripts/m752_parallel_worker_bench.py` (reference, unmodified)
- `mitsake/scrabble_engine/agents.py`
- `mitsake/scrabble_engine/native_bridge.py`
- `mitsake/scrabble_native/src/search.rs`
- installed native `.pyd` if present (`mitsake/.venv/Lib/site-packages/scrabble_native/scrabble_native.cp313-win_amd64.pyd` or glob); **do not** require Linux `.so`
- lexicon file hash (file stays local; do not copy NWL23 off-host)

## Artifacts (create result files only on `--execute`)

- Runner: `mitsake/scripts/m960_m752_16vs4_broader_cohort_profile.py`
- This prereg (not invoked)
- On execute only: `ai-vault-scrabble/AI_Vault/session_checkpoints/2026-12-10-m752-16vs4-broader-cohort-profile.jsonl` and `…-profile.json`

CLI: `--validate-only` (hashes + host + seed-exclusion; **no** `choose`; **no** result write) and `--execute` (full profile). If neither flag: exit 2, execute refused. Both flags together: refuse `--execute`.

## Invocation status

**Not invoked.** This document does not authorize `--execute` in the authoring session. Official seed **20299175** remains unused.

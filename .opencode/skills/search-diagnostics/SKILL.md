---
name: search-diagnostics
description: >-
  Frozen-position search, movegen, and endgame diagnostics (throughput, CPU,
  attribution, exact-solve screens). Use for M752 worker profiles, bag-empty
  ID exact, pruned-trie, native_solve_*_diagnostic, TSC/ETW/Samply, and
  “profile these public states.” Do not use to start games, reserve official
  seeds, or promote defaults from a position screen.
---

# Search diagnostics (not strength)

Diagnostics answer **mechanism / time / parity on frozen public states**. They do **not** establish Macondo strength, keep/revert, or champion defaults. Do not convert **this** diagnostic in place into games; a **new** preregistered route may.

## Live diagnostic

Read `TASK.md` / `AGENT_CURRENT.md` for the authorized measurement. Do not run games, Macondo panels, official-seed reservation, or champion defaults **on this diagnostic** unless those files (or a new prereg they name) authorize it. Match hardware and work accounting. Record wall **and** CPU when timing. Helper watchdog ≠ compute. Seed **20299175** stays unused until a separate prereg.

Closed M752 16-vs-4 broader-cohort work is historical evidence, not a standing ban on other frozen-position diagnostics named on the live route.

## Closed — do not repeat or retune

| Status | Item |
| --- | --- |
| GO_FURTHER_DIAGNOSTIC only | bag-empty ID exact (`native_solve_bag_empty_id_exact`); T* wall geomean **18.56×**; do not raise `EXACT_ENDGAME_TILE_THRESHOLD` |
| NO_CANDIDATE | native pruned-trie; generator-order; streaming; MTD(f); TT action-order; PVS; sparse cross-mask iteration |
| completeness PASS, unwired | Python pruned-word-graph overlay — do not mutate process-global trie |
| ATTRIBUTION_NO_GO | sampled Instant walk-split, period-32 TSC, period-1 TSC, coarse scan-line TSC, PerfView ETW, WPR/Samply |
| not a next integration | pinned Macondo v0.13.9 `simPliesFor` 9–14-ply continuation (M794 inconclusive; M916 harmed) |
| closed redesigns | compact-key prototype, clone/GIL |

Do not treat residual movegen walk share as the next measurement. Do not repeat search-root-exchanges, opening-2LS, scan-line-start-reach, compact-maxscore-dedup, or shadow-bound.

## How to run a diagnostic cycle

1. Preregister cohort, control/treatment, clocks, parity gates, and **what the result cannot claim** before collecting.
2. Prefer isolated APIs: `native_solve_exact_bounded_diagnostic`, `native_solve_bag_empty_id_exact` — leave SearchAgent production dispatch unchanged unless the prereg says otherwise.
3. Use the **preregistered** frozen public-state cohort (M951 when that is the named cohort; otherwise the named fixtures). Diagnostic RNG **0** when that is the frozen protocol. Paired AB/BA.
4. Integrity first: completeness, legal-action parity, fallback counts. Failed integrity → stop; no retune on the same cohort.
5. Write named checkpoint/results under `ai-vault-scrabble/AI_Vault/session_checkpoints/` (path named in AGENT_CURRENT). Do not grep the experiments tree.

Wire `root_census_audit` only when creating a **distinct new runner**, not as a reason to start a game.

Cwd `mitsake/`. After Rust: `.\.venv\Scripts\maturin develop --release`. Focused: `.\.venv\Scripts\python.exe -m pytest tests/ -k <expr> -q`. Cargo: `cargo test` under `mitsake/scrabble_native` (`PYO3_PYTHON` = venv if embed fails). Keep `.venv` `.pyd` unchanged when the prereg says isolated-native.

Implementation from a passing diagnostic: `research-to-implementation`. Games: `match-experiment` only after a **new** preregistered route (not this diagnostic).

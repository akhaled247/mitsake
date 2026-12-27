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

Read `docs/research/METHODOLOGY.md`. Diagnostics answer **mechanism / time /
parity on frozen public states** and are legitimate **exploration or mechanism-
development** evidence. They do **not** by themselves establish Macondo strength,
keep/revert, or champion defaults, and cannot be converted in place into a
confirmation panel; a new stage-appropriate route (materially different
exploration/development probe or prospective preregistered confirmation) is
required. Exploratory/development local diagnostics need lightweight provenance
and do not require formal preregistration, statistical-power, production timing
compliance, or official seed reservation. Privileged-information diagnostics must
be explicitly isolated.

## Live diagnostic

Read `TASK.md` / `AGENT_CURRENT.md` for the authorized measurement. Official/
confirmatory games, Macondo panels, official seed blocks, or champion defaults
require a distinct authorized route/preregistration; a diagnostic-only named
slice authorizes only that diagnostic/exploration unless separately scoped
non-disruptive local probes are allowed by `docs/research/METHODOLOGY.md`.
Match hardware and work accounting when comparing. Record wall **and** CPU when
timing. Helper watchdog ≠ compute. Check `docs/plan/benchmark-seeds.md` for the
actual next unused official seed; never reuse consumed/retired blocks.

Closed M752 16-vs-4 broader-cohort work is historical evidence for that tested
configuration, not a standing ban on other frozen-position diagnostics named on
the live route.

## Candidate/cohort-closed inventory (not automatic mechanism exhaustion)

| Status | Item |
| --- | --- |
| GO_FURTHER_DIAGNOSTIC only | bag-empty ID exact (`native_solve_bag_empty_id_exact`); T* wall geomean **18.56×**; do not raise `EXACT_ENDGAME_TILE_THRESHOLD` |
| NO_CANDIDATE | native pruned-trie; generator-order; streaming; MTD(f); TT action-order; PVS; sparse cross-mask iteration |
| completeness PASS, unwired | Python pruned-word-graph overlay — do not mutate process-global trie |
| ATTRIBUTION_NO_GO | sampled Instant walk-split, period-32 TSC, period-1 TSC, coarse scan-line TSC, PerfView ETW, WPR/Samply |
| not a next integration | pinned Macondo v0.13.9 `simPliesFor` 9–14-ply continuation (M794 inconclusive; M916 harmed) |
| closed redesigns | compact-key prototype, clone/GIL |

Historical candidate closures remain valid evidence for the tested
configuration/cohort. Do not merely repeat/retune them unchanged on the same
cohort; a materially different representation/objective/evaluator/activation/
foundation fix/complement or genuinely new evidence may justify a new
exploration/development route (`docs/research/METHODOLOGY.md`). Do not treat
residual movegen walk share as the next measurement without a new mechanism
question.

## How to run a diagnostic cycle (stage-proportional)

1. Label stage. Exploration/development: record question/mechanism, seam/probe,
   observations, uncertainty, revision/environment/artifacts; adapt within
   budget. Confirmation: preregister cohort, control/treatment, clocks, parity
   gates, analysis/stopping and **what the result cannot claim** before collecting;
   use fresh official seeds if this is a confirmatory panel.
2. Prefer isolated APIs: `native_solve_exact_bounded_diagnostic`,
   `native_solve_bag_empty_id_exact` — leave SearchAgent production dispatch
   unchanged unless a confirmation/promotion route explicitly says otherwise.
3. Use the frozen/named cohort appropriate to stage; confirmation uses a
   preregistered fresh cohort with seeded independence. Diagnostic RNG **0** when
   the frozen protocol requires it; paired AB/BA where measurable. Exploratory
   probes may exceed production timing if cost/recoverability is recorded; do
   not call them production-ready.
4. Integrity first: completeness, legal-action parity, fallback counts. Failed
   integrity → stop/report; no retune on the same cohort as if valid evidence.
5. Write named checkpoint/results under `ai-vault-scrabble/AI_Vault/session_checkpoints/`
   or named vault artifacts. Do not grep the experiments tree.

Wire `root_census_audit` only when creating a **distinct new runner**, not as a
reason to start an official game.

Cwd `mitsake/`. After Rust: `.\.venv\Scripts\maturin develop --release`. Focused: `.\.venv\Scripts\python.exe -m pytest tests/ -k <expr> -q`. Cargo: `cargo test` under `mitsake/scrabble_native` (`PYO3_PYTHON` = venv if embed fails). Keep `.venv` `.pyd` unchanged when the prereg says isolated-native.

Implementation from a passing diagnostic: `research-to-implementation`. Games: `match-experiment` only after a **new** preregistered route (not this diagnostic).

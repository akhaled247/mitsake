# Foundational remediation review

**Reopened 2026-12-27 UTC.** The previous closeout below is a record of the
handoff, superseded for live status by [the register](REMEDIATION_REGISTER.json).
The development branch was frozen at 51e5c7cd4d710bb511f80fbc7608d96b4066ab40
plus 31 modified files under mitsake and test_foundational_integrity.py.
The tracked engine diff SHA-256 was
`59797dd212cea3b29996a5e2f1a6e83461cc0ac4d1789daa7df0dbb32e14ba1b`.
The installed native extension SHA-256 was
`056af6f8623e1e1ba9df9b2b9d3ad595101f61f8f88411501194ba2bc491133b`.
A separate release build passed all 37 existing endgame tests.

Additional counterexamples on that snapshot

- A serialized fixture flag admitted substituted letters and reconstructed
  public information from the hidden split. A third rack and an empty board
  array could pass validation. A pass could advance an unsupported rules mode.
- A root player of 2 panicked inside the native exact solver. A subsequent
  valid call reported a poisoned trie. With five scoreless turns, no words,
  racks A and B, scores 0 and 1100000000, both solvers advertised -1000000000
  instead of the arithmetic result -1099999998. This input is outside physical
  play. It tests the rejection boundary.
- The diagnostic bag-empty iterative-deepening solver skipped failed actions
  at two levels. Its Python result already carried exact=False. A draw-order
  collision in the shared key does not implicate the bag-empty production solve.
- An inner disabled move-generation cache discarded the outer cache and its
  counters. Reproductions for these four Rust boundary cases failed before
  correction and passed in the isolated build. This is implementer evidence.

## Integrated review resolution (2026-12-27 UTC)

**Status: closed and reconciled.** Astra's isolated review corrections were
applied to the live working tree (32 review-scoped files, text-identical to the
isolated lab), the native extension was rebuilt
(`maturin develop --release`), and the corrections were re-verified in the live
tree. Current foundation component hashes: source
`0e48dc88358b2dd0079536453d5dd223bfc52edcc5eede17e28a1b453ce4a969`, config
`bd187dc9a0c567183a4319b89b27f35b5c885035e6df54265134190fc9391bc6`,
installed extension SHA-256
`431593084630e7f9353935585d3688bc16bf56ef9288ffd909f877bb87ec336a`.
The register now records 11 closed items, zero release blockers, zero active
experiment restrictions and `completion_claimed: true`; the deterministic gate
reports `ok: true` with 24 subsystem rows.

### Counterexample dispositions

- **Serialized state bypass / malformed boundaries:** the private
  `_synthetic_tile_state` flag was removed. `Game.from_dict`/`Game.apply` and
  native snapshot parsing validate live/terminal consistency, board shape and
  cells, turn, scores, rack cardinality, blank roles and the exact physical
  inventory. Small alphabets use explicit 100-tile `Game` subclasses in tests.
- **Invalid native perspective / sentinel / trie poisoning:** native exact,
  outcome and DFPN entry points validate root player, turn and score bounds
  before indexing or arithmetic; invalid calls return errors without poisoning
  the trie. A subsequent valid solve is tested.
- **Diagnostic bag-empty skipped actions:** `IterationStop` now distinguishes
  deadline interruption from an invalid generated transition; failed actions
  propagate errors rather than becoming skipped actions or pass/sentinel.
- **Horizon sign reversal:** bounded PEG transposition values are reused only at
  the exact requested depth; a different horizon supplies a move hint, not a
  value bound. The reversal fixture is covered by a Rust regression test.
- **Nested move-generation cache loss:** the context-cache guard restores the
  prior cache entries, enabled flag and counters on drop.
- **Native/Python boundary and asset isolation:** board-cell and placement
  validation, canonical hidden order, strict KLV2 graph/finite/zero semantics,
  asset-generation invalidation and an RLock around process-global native
  assets close the review boundary cases. `audit_leave_domain.py --lookups`
  cross-checked all 914,624 retained leaves across both readers.

### Verification evidence

- Focused integrated Python boundary/state/proof/oracle/parity suites passed
  except tests requiring unavailable optional `psutil`/`scipy`.
- `cargo test --release --manifest-path mitsake/scrabble_native/Cargo.toml --lib -- --test-threads=1`:
  **198 passed, 0 failed, 4 ignored** (including new perspective, DFPN,
  diagnostic-iteration, horizon, and nested-cache regressions).
- Independent harness checks: five live probes passed (`tile_conservation`,
  `info_set_canonical`, `atomic_exchange`, `blank_scoring`,
  `small_movegen_reference`); `docs/research/foundation/tests` passed **12/12**;
  read-only health reports **11 verified, 0 failed, 0 stale, 0 unknown** items.
- `tests/test_m1026_move_stability_screen.py` (the prior borderline timing test)
  passed **4/4** in isolation.
- Integrated full pytest (same exclusions as baseline: 15 modules fail
  collection because local optional `scipy`/`psutil` are unavailable):
  **40 failed, 1984 passed, 10 skipped** in 1337.46 s. Four failures were
  test-fixture forms invalidated by the stricter boundaries, not engine
  defects; they were aligned while preserving assertions:
  `tests/test_blank_movegen.py` (give the second rack 7 physical tiles),
  `tests/test_ex043_replay_positions.py` (use the consistent serialized public
  view), `tests/test_m731_information_set.py` and
  `tests/test_search_endgame.py` (designate board blanks). Re-running all 40
  previously failed nodes produced **36 failed, 4 passed** in 11.28 s; the
  remaining 36 are all in the disclosed baseline environment/archive
  categories: 20 M996 `scipy`, 2 M957 `scipy`, 10 `psutil` runtime/oracle
  failures, 1 missing historical native symbol (`M1011`), 1 missing relocated
  `tasks/todo.md`, and 2 root docs/seed-registry assertions. Effective result
  after alignment: **36 failed, 1988 passed, 10 skipped**; no engine-source
  failure remains.

### Residual limitations

- No strength/panel, seed reservation, default change or promotion was run;
  this closes foundational correctness remediation only.
- The worktree remains dirty (including unrelated M1472/persistence/harness
  work); it is not a validated production identity or promotion.
- Local environment still lacks optional `scipy`/`psutil` and the documented
  relocated/archive fixtures; those baseline failures are disclosed rather
  than suppressed. Hard wall-clock maxima remain subject to OS scheduling;
  exact search remains bounded/oracle-scoped; diagnostic-only native helpers
  may require canonical caller ordering.

## Prior handoff report (historical)

Date: 2026-12-26
Register: [`REMEDIATION_REGISTER.json`](REMEDIATION_REGISTER.json)
Gate: [`remediation_gate.py`](remediation_gate.py)
Branch context: routine development on `develop` (protected `main` unchanged; no push,
merge, history rewrite, seed reuse, or default/champion promotion performed).

## Scope

This closes the eleven foundational findings listed in the remediation register and reconciles
the original finding IDs `F-001`, `F-002`, `F-004`, `F-006`, `F-015`, `F-016`, `F-017`,
`F-018`, `F-021`, `F-022`, `F-025`, `F-026`, `F-027`, `F-028`, `F-029`, `F-030`, `F-031`.
It makes no strength claim and changes no champion default. Historical experiment evidence,
including M1472's integrity stop and `INVOKED_RETIRED` seed dispositions, is preserved.

## Finding dispositions

| Finding | Disposition | Principal evidence | Remaining limitation |
| --- | --- | --- | --- |
| `FOUND-INFO-01` | `RESOLVED_VERIFIED` | Public-view physical-inventory derivation with sorted keys; canonical Python sampling/refill, m692 serialization, `native_bridge`, and primary native search wrappers; M1462/foundation/parity tests; harness `info_set_canonical` probe. | Diagnostic-only native helpers outside the primary wrappers may require caller canonical unseen order. |
| `FOUND-ATOM-02` | `RESOLVED_VERIFIED` | Python `Game.apply` full snapshot/rollback and validate-before-mutate exchange; native local working snapshots, validation and conservation; rejected-action parity and malformed-snapshot tests; harness `atomic_exchange` probe. | Historical synthetic parity fixtures with overfull racks remain allowed; production construction keeps standard racks. |
| `FOUND-INV-03` | `RESOLVED_VERIFIED` | Exact per-letter + blank counter comparison in Python and native authoritative boundaries; transition conservation; mutated-distribution rejection tests; harness `tile_conservation` probe. | Exact physical boundary applies to authoritative states; historical abstract oracle fixtures are explicitly marked private synthetic fixtures. |
| `FOUND-EXACT-04` | `RESOLVED_VERIFIED` | Exact/alpha-beta/outcome/DFPN/root action failures propagate to `Err` or explicit incomplete; failed searches do not publish failed TT nodes; empty-bag eligibility and sorted-bag key limitation tested/documented; cargo full release oracle/timeout/cache/failure-propagation tests passed. | Exact search remains bounded and verified on eligible empty-bag positions/oracle fixtures, not all game states. |
| `FOUND-EVAL-05` | `RESOLVED_VERIFIED` | Python/native KLV2 missing returns `None` while genuine zero is preserved; heuristic fallback and exposure decision match across backends; `match_margin_weight` scoped to linear depth-2 spread utility and rejected for non-linear objectives; [`EVALUATOR_SEMANTICS.md`](EVALUATOR_SEMANTICS.md); KLV2/evaluator/margin tests and harness `blank_scoring` probe. | Handcrafted heuristic values are baseline placeholders, not a strength claim; archival opt-in evaluators are not promoted. |
| `FOUND-BUDGET-06` | `RESOLVED_VERIFIED` | Nested finite movegen deadlines intersect with outer deadlines and preserve interruption; no-deadline exhaustive helpers explicitly disable/restore; partial/interrupted/fallback/clock/budget tests passed including nested-deadline regression. | Wall-clock maxima remain subject to host scheduling; no new timing panel was run. |
| `FOUND-CONFIG-07` | `RESOLVED_VERIFIED` | `Depth2ConfigGuard` RAII restores all depth-2 thread-local flags on success/error; invalid native depth-2 configuration cannot leak into later agent action/RNG; canonical installer restore/idempotency tests; harness foundation tests passed. | Diagnostic profile arming and test-only forced-interrupt hooks remain process-local development controls. |
| `FOUND-PARITY-08` | `RESOLVED_VERIFIED` | Shared Python/native game transition, malformed-input, terminal mode, blank play/exchange, KLV2 zero/missing and search boundary parity tests passed; cargo and Python targeted parity suites passed. | Research-only diagnostic native entry points are not all Python-wrapped; production boundary parity is the verified scope. |
| `FOUND-MOVEGEN-09` | `ALREADY_SATISFIED_VERIFIED` | Existing exhaustive small-lexicon/small-board oracles, premium/cross-word/blank/duplicate/incremental/deadline tests, cargo release movegen/score suite, game parity tests and harness `small_movegen_reference` live probe all passed. | Independent oracles are small-fixture based; full NWL23 exhaustive enumeration is not feasible. |
| `FOUND-SUBSYSTEMS-10` | `RESOLVED_VERIFIED` | All 24 register subsystem rows now have specific invariants, dependencies, coverage, residual risks, production relevance, owner and status; strengthened deterministic gate requires these fields. | Residual risks are recorded rather than claiming exhaustive formal verification. |
| `FOUND-INTEGRATION-11` | `RESOLVED_VERIFIED` | Verified restrictions lifted into restriction history; release blocker list cleared only after item verification; deterministic gate reports no open items/errors; historical evidence and seed dispositions preserved. | No new strength panel; baseline environment/test failures are disclosed below and left unresolved rather than hidden. |

## Key implementation areas

- **Public information boundary:** `Game.public_view` derives canonical unseen from physical
  inventory minus public board and acting rack; depth-2 refill bag, Python sampling, m692
  deserialization, `native_bridge`, and primary native search wrappers use sorted unseen.
- **Transactional state:** Python `Game.apply` snapshots all mutable state including RNG and
  rolls back any failure; native transitions validate and commit a working copy; exact
  physical distribution is checked at public boundaries and tile multiset conservation is
  checked on transitions.
- **Exact search:** all production exact/DFPN/outcome paths propagate application failures or
  report incomplete results; failed searches do not publish TT entries; bag-empty eligibility
  and ordered-bag key limitations are explicitly tested/documented.
- **Evaluation:** native and Python KLV2 missing/zero semantics match; exposure fallback is
  decided by lookup success; additive margin weight is scoped and proven inert for linear
  spread depth-2 rather than silently ignored for other objectives.
- **Deadline/configuration isolation:** nested finite movegen deadlines cannot extend outer
  deadlines; depth-2 thread-local configuration is restored via RAII on normal and exception
  exits.
- **Verification artifacts:** `tests/test_foundational_integrity.py`,
  `tests/test_rust_game_parity.py`, `tests/test_klv2_reader.py`,
  `tests/test_m1462_canonical_unseen.py`, `tests/test_rust_depth2_parity.py`, Rust endgame/
  movegen/game tests, and harness independent live probes.

## Verification summary

- **Focused Python suites:** all selected focused suites passed after fixes, including
  foundational integrity, game, KLV2, Rust game/search parity, M1462 canonical unseen,
  depth-2 rollout, telemetry, M1013 canonical fixture, M1450/M1451 fixture, M808 bagless
  bridge, EX257 posterior and search-endgame tests.
- **Native parity subset:** `SCRABBLE_NATIVE=1` focused foundation/game/KLV2/game-parity/
  depth2/canonical tests passed (59 passed).
- **Rust full release library suite:**
  `cargo test --release --manifest-path mitsake/scrabble_native/Cargo.toml --lib -- --test-threads=1`
  passed **192 tests, 0 failed, 4 ignored** (including new exact failure-propagation,
  config-guard, nested-deadline and tile-invariant tests).
- **Harness independent checks:** `foundation_checks.py run --write-records` passed all five
  live probes (`tile_conservation`, `info_set_canonical`, `atomic_exchange`, `blank_scoring`,
  `small_movegen_reference`); the six remaining item checks were recorded with fresh
  dependency hashes from the independent oracle/cargo and focused-suite evidence
  (`exact_search_integrity`, `deadline_isolation`, `config_isolation`,
  `native_python_parity`, `subsystem_coverage`, `integration_reconciliation`); harness
  foundation tests passed 12/12 and read-only `foundation_guard health` reports 11 verified,
  0 stale, 0 failed, 0 active blockers/restrictions.
- **Deterministic remediation gate:** `remediation_gate.py` returns `ok: true`, zero open
  items, zero release blockers, 24 subsystem rows, with `completion_claimed: true` only after
  all item evidence fields are populated.

## Baseline environment and pre-existing test failures

The full pytest command without exclusions fails collection on 15 modules because the local
venv lacks the pre-existing optional `scipy` and `psutil` packages (scripts such as
`m649_analyze_screen`, `m659_cpu_feasibility`, `m742_subgame`, and profiling scripts import
them). Running the suite with those 15 collection-error modules excluded also surfaces
pre-existing environment/archive failures:

- `scipy`/`psutil` runtime failures in M996 paired-strength analysis, M957, M664 outcome
  trainer, M681/M682/M683/M698/M699/M731/M738 exact-oracle tests (same missing packages).
- Console-script CLI tests (`test_cli_decision_budget.py`) fail because the current local
  editable installation exposes only the native extension entry point, not the Python
  package path in a subprocess (packaging/environment issue; no CLI source was changed).
- `test_m1011_validate_only_passes` expects a historical native function
  `last_spread_min_top4_activation_count` that is absent from the current source tree.
- `test_ops_dashboard_state.py` expects a relocated `tasks/todo.md` path; the current
  repository layout has no root `tasks/todo.md`.
- Two `test_root_benchmark_harness.py` checks fail on current lifecycle/seed-registry
  documentation text, which was changed by unrelated concurrent harness work, not by
  engine remediation.

- **Full-suite result at transfer:** the excluded-import full run completed:
  **40 failed, 1919 passed, 10 skipped in 1522.35s** (2026-12-26 19:50 local; log
  `C:\Users\abdul\AppData\Local\Temp\mitsake_full_final2.txt`). 39 failures are the
  pre-existing missing-package/environment/archive categories below (20 M996 `scipy`,
  10 `psutil` runtime/oracle failures, 2 M957 `scipy`, 3 CLI packaging, 1 missing historical
  native function, 1 relocated `tasks/todo.md`, 2 root docs/lifecycle assertions). One
  additional unresolved borderline timing failure was observed:
  `tests/test_m1026_move_stability_screen.py::test_m1026_move_stability_court_on_first_fixture`
  (`control_work_ok` false with `root_wall_seconds` 6.0127 vs the court threshold; likely
  host-load/timing-related, no source fix attempted after the owner pause). Re-check in
  isolation after transfer/resume before drawing any conclusion.

## Residual uncertainty and follow-up

- Subsystem-specific residual risks are recorded in the register (small-fixture oracle scope,
  archival opt-in paths, host timing variance, local restricted KLV2 asset availability).
- No new strength panel or champion-default promotion was attempted; future competitive work
  must use fresh preregistered seeds and the established adoption gates.
- The local workspace remains a dirty development worktree with unrelated harness/research
  changes preserved; provenance records should be refreshed at the next clean checkpoint.

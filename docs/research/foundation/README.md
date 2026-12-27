# Research integrity foundation (automated enforcement layer)

Harness-owned, dependency-aware infrastructure for maintaining and observing
the **foundation** of Mitsake research: authoritative production identities,
semantic contracts, independent verification, prerequisite admission, and
evidence-backed health/ROI visibility.

Authority boundaries:

- `REMEDIATION_REGISTER.json` and `remediation_gate.py` are **main research
  agent owned**. This harness layer reads the register and never edits it or
  engine source.
- `PRODUCTION_IDENTITIES.json`, `SEMANTIC_CONTRACTS.json`,
  `CAPABILITY_DEPENDENCY_INDEX.json`, `FOUNDATION_HEALTH.json`,
  `FOUNDATION_SCAN.json`, `verification/`, and the tools/tests here are
  derived/deterministic harness artifacts.
- No LLM calls, new Python dependencies, background daemon, seed reservation,
  or engine changes are introduced by these tools.

## Architecture layers and dependencies

| Layer | Capability | Depends on | Primary artifacts / checks |
| --- | --- | --- | --- |
| **L0** normative assets | Lexicon/ruleset/tile facts, asset hashing | — | `mitsake/lexicons/nwl23.txt`, Macondo assets; `tile_conservation`, `blank_scoring`, `small_movegen_reference` |
| **L1** engine semantics | Public-information canonicalization, atomic transitions, move generation, scoring/eval, exact-search proof semantics, native/Python parity | L0 | `mitsake/scrabble_engine/`, `mitsake/scrabble_native/src/`; `info_set_canonical`, `atomic_exchange`, parity validators |
| **L2** identity/config/clock | Production/champion/comparator/baseline identities, declared config deviations, F-032 resolution, clock contract | L0, L1 | `foundation_guard.py` identity commands, `PRODUCTION_IDENTITIES.json`, `validate_clock_contract` |
| **L3** semantic contracts | 10 evidence levels, 22 semantic quantities, cross-quantity compatibility, provenance/contamination validation | L2 | `contracts.py`, `SEMANTIC_CONTRACTS.json` |
| **L4** independent verification | Independent reference validators, mutation probes, tiny live probes, dependency-keyed verification records | L0–L3 | `foundation_checks.py`, `verification/*.json`, `tests/` |
| **L5** admission controls | Preflight checks for identity, comparator config, assets, verification cache freshness/invalidation, clock contract, statistical registration, dataset splits, provenance/contamination, early falsification, output schema, seed availability, active restrictions/blockers, regression protection | L2–L4, seed ledger, remediation register | `foundation_guard.py admission --manifest FILE` |
| **L6** observability/ROI | Health categories (no composite score), identity drift, descriptive ROI, complexity/duplication scan, capability/dependency index, dashboard Foundation tab | L2–L5 | `health`, `scan`, `capabilities`; `FOUNDATION_HEALTH.json`, `FOUNDATION_SCAN.json`, `CAPABILITY_DEPENDENCY_INDEX.json`; `observability/` |

The machine-readable layer/capability/dependency map (including reused existing
capabilities and remediation item dependencies) is
`CAPABILITY_DEPENDENCY_INDEX.json`.

## Authoritative identities and F-032 resolution

`PRODUCTION_IDENTITIES.json` resolves role confusion with explicit identities:

- `historical_validated_champion` (`champion-guarded-legacy-depth1`):
  historical documented champion config with **`reject_score_sacrifice_override: true`**;
  not redefined by the current dirty worktree.
- `m1425_external_match_comparator` (`m1425_production_comparator`):
  parsed from `mitsake/scripts/m1425_production_transfer.py`, with
  **`reject_score_sacrifice_override: false`** declared as an intentional
  experiment-comparator divergence from the historical champion (F-032).
  Admission requires comparator deviations to be explicitly listed in
  `declared_config_differences`.
- `current_worktree_production` and `current_worktree_experimental_baseline`:
  resolved current-worktree defaults/clock/rules/assets/dependency versions and
  component hashes. Status is intentionally guarded, e.g.
  `dirty_worktree_unverified_native_binary_stale`; it is not a validated
  promotion.
- `best_unpromoted_candidate`: no validated unpromoted candidate currently
  asserted.

`identity check` compares source, assets, binary, resolved config, clock,
rules and dependency versions against the manifest; drift reports changed
components. The current snapshot is component-hash keyed, so verification
records are reused only while their declared dependencies remain fresh.

## Commands

```powershell
$py = 'C:\GitHub\scrabble\mitsake\.venv\Scripts\python.exe'

# Identity
& $py docs\research\foundation\foundation_guard.py identity snapshot --write
& $py docs\research\foundation\foundation_guard.py identity check --json
& $py docs\research\foundation\foundation_guard.py identity show

# Semantic contracts / provenance
& $py docs\research\foundation\contracts.py list
& $py docs\research\foundation\contracts.py compat raw_action_score terminal_score_settlement
& $py docs\research\foundation\contracts.py check-evidence --file evidence.json
& $py docs\research\foundation\contracts.py check-provenance --file provenance.json --rank 8 --claim-use production_integration

# Independent checks (pure + tiny live probes)
& $py docs\research\foundation\foundation_checks.py list
& $py docs\research\foundation\foundation_checks.py run --write-records

# Admission preflight with dependency-keyed cache reuse
& $py docs\research\foundation\foundation_guard.py admission --manifest manifest.json --json

# Health, complexity scan, capability/dependency index
& $py docs\research\foundation\foundation_guard.py health --check-identity --json
& $py docs\research\foundation\foundation_guard.py health --check-identity --write
& $py docs\research\foundation\foundation_guard.py scan --json
& $py docs\research\foundation\foundation_guard.py capabilities --write

# Tests (isolated fixtures + mutation probes; no live state modified)
& $py -m unittest discover -s docs\research\foundation\tests -p "test_*.py" -v
```

## Admission manifest contract

`admission --manifest FILE` validates declared prerequisites; it does not run
tests or authorize engine changes. It fails closed on invalid or stale
prerequisites and returns structured checks/errors/warnings. Stage-aware
admission (see `docs/research/METHODOLOGY.md`): explicit
`"research_stage": "exploration"` or `"mechanism_development"` runs a
diagnostic/lightweight mode in which identity/comparator/clock/seed-production
fields are optional, identity drift is a warning, and active research
restrictions still apply; it **cannot** admit production-integration/external
evidence levels (rank >=8). Confirmation/promotion and legacy manifests retain
the full strict contract below.

Key fields:

- `experiment_id` — must match seed ledger and restriction checks.
- `evidence_level` — one of the contracts evidence levels (`mathematical_conjecture`
  … `independently_replicated_competitive_improvement`).
- `claim_use` / `claim` / `limitations` — validated against evidence strength;
  proxy/diagnostic evidence cannot claim competitive strength or adoption.
- `identity`, `comparator_identity` — names from `PRODUCTION_IDENTITIES.json`.
  Current identities require drift-free component hashes; comparator
  configuration differences must be declared in `declared_config_differences`.
- `required_checks` — independent verification record IDs; records are reused
  only when fresh for the declared dependency hashes, stale/failed/missing
  records fail closed.
- `required_assets`, `clock_contract` (`requested_decision_ms`,
  `audit_ceiling_ms`, `internal_reserve_ms`, `boundary`), `output_schema`,
  `resource_requirements`.
- `statistical_registration` (`path`, optional `sha256`) and `dataset_split`
  (`exploratory`, `validation`, `heldout` distinct) as required by evidence rank.
- `seed_block` — reserved seed statuses from the existing seed ledger; consumed
  or other-experiment seeds fail.
- `provenance` — required at production-integration rank and above:
  `source_revision`, `identity`/`identity_fingerprint`, `artifacts`
  (`repo-relative path -> sha256`, verified against files), `data_splits`
  (`exploratory`/`validation`/`heldout` item lists with no overlap), and
  `contamination` booleans (`outcome_conditioned`,
  `heldout_touched_during_development`, `hidden_information_used_in_decision`).
  Contaminated held-out data, outcome-conditioned held-out/strength claims, and
  hidden-information decision paths fail.
- `falsification_plan` — required at production-integration rank and above:
  `metric`, `threshold`, `decision_rule`; early falsification is recorded
  before evidence is interpreted.
- Active experiment restrictions and production release blockers in the
  remediation register are enforced; any `REGRESSION_DETECTED` item blocks
  affirmative evidence at proxy rank and above.
- Production-integration/external ranks also require clean source and a native
  binary not older than native source; open release blockers block external
  claims; statistical preregistration is required for external/replicated ranks.

## Independent checks and regression protection

`foundation_checks.py` contains:

1. **Pure independent validators/reference checks** that reject defective
   implementation/result fixtures without importing engine code: exact tile
   distribution conservation (100 tiles, per-letter counts), atomic rollback,
   hidden-allocation information-set serialization equivalence, movegen/scoring
   reference comparison, blank scoring, exact proof result semantics,
   transposition-key sufficiency, clock contract and charged-time accounting,
   config isolation under interleaving, native/Python parity, evaluation
   perspective/unit consistency, and artifact hashes.
2. **Read-only tiny live probes** on the current Python engine:
   `tile_conservation`, `info_set_canonical`, `atomic_exchange`,
   `blank_scoring`, `small_movegen_reference`. They use tiny fixtures,
   temporary directories, and no official seeds; they do not replace main
   agent route-required test suites or engine remediation.

Verification records are written by explicit `--write-records` only, include
`depends_on`/`dependency_hashes` and `item_ids`, and become stale automatically
when dependencies change. `tests/test_foundation_guard.py` exercises isolated
temp fixtures, negative/mutation cases, cache reuse/invalidation, restriction
and comparator-deviation enforcement, health lifecycle, and live-probe
rejection paths.

## Current health (measured on this snapshot)

- **Health counts:** `verified=0, failed=0, unknown=11, stale=0, not_applicable=0`.
- **Production release blockers:** `FOUND-INFO-01`, `FOUND-ATOM-02`,
  `FOUND-INV-03`, `FOUND-EXACT-04` remain open in the main-owned register.
- **Active restrictions:** public unseen ordering defect (M1461/M1463),
  exact-search proof/cache confirmatory restriction, and timed-panel
  deadline/global-state restriction for paths not verified. See
  `FOUNDATION_HEALTH.json` for full text and removal conditions.
- **Identity status:** current worktree is dirty with amended engine sources and
  native extension older than native source; identity drift is **none** against
  the manifest. This snapshot is **not** production-verified; it cannot support
  rank ≥8 admission until main remediation closes, native extension is rebuilt,
  and independent checks are rerun.
- **ROI indicators (descriptive only):** 16 registered experiments; outcomes
  `no_advance=10`, `invalid_or_aborted=2`, `pending_validation=2`,
  `diagnostic_or_other=2`; 5 verification records, all `pass` for tiny live
  probes; recorded game-total search ms sum is 0 across 0 records (no metric
  with that explicit key yet). These are descriptive, not targets or costs.
- **Complexity scan:** `duplicate_panel_tools` (available near-duplicate
  M1467/M1468 panel tools), `native_binary_stale_vs_source`,
  `open_foundation_release_blockers` (warn); `historical_vs_m1425_divergence`
  and `champion_registry_dated` (info). No historical scripts are rewritten.
- **Dashboard:** observability adds a read-only **Foundation health** tab
  (`FoundationHealthCollector`, 60 s interval, stale preserve) showing identity
  status/drift, health categories, blockers/restrictions, descriptive ROI,
  remediation item/subsystem statuses, and alerts for blockers/failed/drift.
  No composite score is computed.

## Measured overhead (local, idle machine, 3-run warm medians)

| Operation | Time |
| --- | --- |
| `identity_check` (cached file hashes) | ~0.48 s |
| `compute_health` (disk manifest only) | ~0.003 s |
| `compute_health(check_identity=True)` | ~0.98 s |
| `scan_complexity` | ~0.06 s |
| `build_capability_dependency_index` | ~0.002 s |
| foundation unit tests (12 tests) | ~3.7 s |
| tiny live probes (5) | ~0.53 s |
| observability test suite (26 tests) | ~0.9 s |

No persistent background work is added by foundation tools; the dashboard's
existing process refreshes the foundation collector with the other collectors.

## VCS policy integration

Repository commits and PR titles follow
[`../workflow/VERSION_CONTROL_POLICY.md`](../workflow/VERSION_CONTROL_POLICY.md)
(Conventional Commits 1.0.0; absolute prohibition of co-authorship/AI
attribution; explicit staging; staged-content secret/restricted-asset/large-file
checks via tracked `.githooks/pre-commit` and `commit-msg`). Foundation and
harness artifacts are additive and contain no engine history rewrites.

## Limitations and rollback

- The layer reports `unknown` whenever independent verification is absent or
  the register item is open; it never infers `verified` from a passing check
  while the main register remains unresolved. It does not replace the main
  developer's remediation work or formal adoption/integrity gates.
- Static scans and capability index are deterministic heuristics/derived maps,
  not proof of absence of defects.
- `PRODUCTION_IDENTITIES.json` captures a worktree snapshot; regenerate and
  review after legitimate source/config changes. Dirty worktree identity is
  explicitly unverified.
- Rollback: remove the harness-owned files (`contracts.py`,
  `foundation_checks.py`, `foundation_guard.py`, `tests/`,
  `SEMANTIC_CONTRACTS.json`, `PRODUCTION_IDENTITIES.json`,
  `FOUNDATION_HEALTH.json`, `FOUNDATION_SCAN.json`,
  `CAPABILITY_DEPENDENCY_INDEX.json`, `verification/`, this README) and the
  observability foundation collector/tab; leave the main-owned
  `REMEDIATION_REGISTER.json`/`remediation_gate.py` untouched.

# Reliability verification toolkit

Local deterministic procedures supporting
`.opencode/skills/deepseek-research-reliability/SKILL.md` and the stage-aware
methodology in `docs/research/METHODOLOGY.md`. `check-record` is stage-aware:
explicit `research_stage: exploration|mechanism_development` uses lightweight
provenance validation and rejects confirmation/promotion claims, statistical
blocks, strength claims, or official seed blocks; `confirmation`/`promotion`
and legacy records without a stage retain the full strict checks.

Lightweight exploration/development records can be created automatically with
provenance (revision, environment, artifact hashes, date) via
`docs/research/tools/harness_support.py capture ...`; it runs the stage-aware
validation below. Manual templates remain available. See
`docs/research/SUPPORT_MANIFEST.md` for exact commands.

## Scripts

- `reliability_gate.py`
  - `check-matrix <matrix.json> [--require-complete]` validates the
    requirements-to-test matrix fields and certification evidence.
  - `check-record <record.json>` validates stage-appropriate records:
    lightweight exploration/mechanism-development provenance or strict
    evidence-backed claims, risk-tier requirements, statistical validation,
    contamination checks, diff-audit hygiene, and stale/revision evidence.
  - `audit-diff --repo <path> --base <git-ref> [--justification <file>]` is
    read-only and flags deleted test files, removed assertions/tests, added skip
    markers, and touched benchmark/reference-condition files. Exits nonzero if
    findings lack a justification file.
- `mutation_probe.py` applies exact find/replace mutations inside a detached
  temporary git worktree, runs a test command per mutant, restores the file, and
  reports detected/surviving mutants. It never edits the active checkout and
  refuses a dirty repository unless `--allow-dirty` is passed (still using HEAD).
- `score_reliability_benchmark.py --responses <dir>` scores response JSON files
  against `benchmark_cases.json` (defect detection, clean-case false positives,
  test discrimination, regression retention, verification evidence, optional
  allowance/time).

## Templates

- `requirements_matrix_template.json` — confirmation/promotion and retained
  production implementation correctness.
- `verification_record_template.json` — strict confirmation/promotion (and
  legacy) verification record.
- `exploration_record_template.json` — lightweight exploration provenance
  (question/investigation/observations/uncertainty/artifacts/revision).
- `mechanism_development_record_template.json` — lightweight mechanism
  development record (mechanism/assumptions/iterations/observations/material
  differences/unresolved uncertainties).
- `benchmark_cases.json`

## Current project tooling status (2026-12-26)

- Python: ~349 test files in `mitsake/tests`; pytest 9.1.1, sympy installed;
  hypothesis/z3/scipy/statsmodels/pandas not installed. Use sympy for symbolic
  checks now; propose installing Hypothesis/Z3 separately if justified.
- Rust: ~250 test markers in `mitsake/scrabble_native`; cargo/rustc installed;
  cargo-mutants/cargo-nextest absent. Use targeted isolated mutations via
  `mutation_probe.py`; propose cargo-mutants separately if broader coverage is
  justified.
- Go: `go` installed; `engine/` has no Go source yet, so Go fuzz/race/staticcheck
  infrastructure is deferred until Go code exists.
- Modulator is not installed/activated; see `MODULATOR_COMPATIBILITY.md`.

## Verification of the toolkit itself

Synthetic fixture tests were run before documenting completion: gate rejects
stale evidence/incomplete matrix/tier-2 gaps and accepts a valid record; diff
audit flags deleted test/unjustified change; mutation probe detects a caught
mutant and reports a surviving mutant on a disposable git repo; benchmark scorer
returns expected metrics on synthetic responses. See `SELF_TEST_EVIDENCE.md`.

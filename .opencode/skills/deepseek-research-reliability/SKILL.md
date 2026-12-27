---
name: deepseek-research-reliability
description: >-
  Operational reliability system compensating for DeepSeek V4.1 Flash 1214 High
  weaknesses: requirements-to-test traceability, discriminating tests, mutation
  probes, independent oracles, property/metamorphic checks, regression-test
  retention, post-edit verification, evidence-backed claims, scientific/math
  compensation, imperfect-information integrity, fresh-context adversarial
  review, bounded repair, risk tiers, and experiment completion gates. Load for
  consequential experiments, material implementation, new tests, mathematical
  derivations, correctness failures, review/acceptance, infra changes, behavioral
  drift, or repeated failures. Never overrides AGENTS.md/CONSTRAINTS.md or
  enables paid inference/plugins.
license: MIT
metadata:
  version: "1.0"
  installed: "2026-12-26"
---

# DeepSeek research reliability (Mitsake)

Treat the model as a fallible research worker. Use external evidence,
reproducible computation, discriminating tests, adversarial review, and explicit
acceptance criteria. Passing tests is not correctness; self-review is not
independent verification; more reasoning tokens is not better reasoning; a
positive experiment is not a validated conclusion; a faster engine is not a
stronger engine.

## Authority, evidence, and activation

`AGENTS.md`, `CONSTRAINTS.md`, `TASK.md`, `AGENT_CURRENT.md`,
`scrabble-autonomous-research`, and formal adoption/seed/integrity gates win.
Do not enable paid fallback, install executable plugins, or change provider
auth. Evidence register: `docs/research/reliability/DEEPSEEK_EVIDENCE_REGISTER.md`
(official model card/API docs, independent Bito eval, non-peer-reviewed
Workhorses preprint, inaccessible community anecdotes marked low-confidence).
Modulator audit (not installed): `docs/research/reliability/MODULATOR_COMPATIBILITY.md`.
Toolkit: `docs/research/reliability/README.md`.

## Stage-aware application (read `docs/research/METHODOLOGY.md`)

This skill protects the **validity of claims**, not a requirement that all
discovery look like a confirmatory trial:

- **Exploration:** lightweight stage record (question/anomaly, probe/investigation,
  observations, uncertainty, artifacts, revision/environment). Informal,
  adaptive, unusual, expensive or privileged-isolated diagnostics are allowed;
  no formal preregistration, statistical significance, minimum n/power,
  production timing compliance, or requirements matrix is required. Targeted
  correctness checks still apply to any code claimed to run. Never claim
  strength/adoption or consume official seed blocks.
- **Mechanism development:** lightweight stage record (mechanism, hypothesis,
  assumptions, adaptive probes/ablations/interactions, observations, cost/timing
  and uncertainties, material difference when reconsidering prior failures).
  Correctness tests are proportional to changed/computational claims; no
  confirmation or promotion claim from development data.
- **Confirmation:** all rigorous requirements in this skill apply (prospective
  design, fixed candidate/config, independent seeds, statistical acceptance,
  audits, reliability record/matrix, independent review as risk requires).
- **Promotion:** all confirmation evidence plus the existing promotion/
  correctness/regression/native/timing/adoption gates.

`reliability_gate.py check-record` routes explicit `research_stage`
`exploration`/`mechanism_development` records through lightweight provenance
validation and rejects confirmation/promotion flags, statistical blocks,
strength-level claims, or official seed blocks in those stages. Legacy records
without `research_stage` retain strict confirmation checks. Never classify work
as exploratory/development to evade a confirmation/promotion gate.

Load this skill when: designing consequential experiments; implementing material
changes; writing/altering tests; deriving estimators/search math; investigating
correctness failures; reviewing candidates; accepting benchmark improvements;
changing research infrastructure; detecting drift; recovering from repeated
failures. Apply it stage-proportionally; do not load every turn or paste full
skill bodies back.

## Risk tiers (do not downgrade to avoid verification)

Tier is selected by the evidence/implementation claim being made, not by whether
exploration is allowed. A rough exploratory prototype may stay lightweight with
targeted checks and an exploratory record; the moment a correctness/confirmation/
promotion claim is made, the applicable stricter tier applies.

| Tier | Examples | Minimum verification |
| --- | --- | --- |
| 0 Routine | reading logs, aggregating existing results, updating records, exploratory observations without implementation claim | lightweight provenance/record; no independent review |
| 1 Low-risk implementation | small tooling, isolated perf change, straightforward reproducible bug fix, isolated prototype | targeted tests for changed surface, diff inspection, appropriate stage record |
| 2 Material algorithmic | search policy, evaluation function, simulation, pruning, opponent model, new tests | requirements matrix, discriminating tests, differential/property testing, post-edit verification, fresh-context/independent review — required for confirmation/promotion or accepted production implementation |
| 3 Research-critical | core move generation, benchmark/statistical methodology, new mathematical estimator, major architecture, claimed breakthrough | rigorous independent verification, adversarial testing, exact small-case checks where applicable, independent confirmatory evaluation |

## Requirements-to-test traceability

Before material algorithmic/architectural/bug-fix work, create a compact
requirements-to-test matrix (template:
`docs/research/reliability/requirements_matrix_template.json`). Lightweight for
exploratory changes; complete for engine correctness, search mathematics,
evaluation integrity, benchmark infrastructure. Each row must contain: `id`,
requirement, expected behavior, relevant invariant, known failure mode,
implementation location, test/verification method, expected result, acceptance
criterion, and explicit error/boundary cases. After implementation certify each
applicable row with actual evidence; a passing suite alone does not certify all
requirements. Use `reliability_gate.py check-matrix <file> --require-complete`.

## Test discrimination: test the tests

A useful test distinguishes correct from plausible incorrect implementations.
For material changes: identify plausible wrong implementations; design inputs
where correct/incorrect differ observably; derive expected results independently
(not by copying production algorithm; metamorphic relation is the exception);
confirm correct passes and at least one relevant incorrect implementation fails;
retain the regression test. For bug fixes, show the test fails against original
defective behavior when feasible; for new features use deliberately incomplete/
mutated implementations. Reject tautological assertions, overly permissive
tolerances, meaningless snapshots, and tests that cannot fail for the claimed
defect. Record `test_discrimination` entries with reproduced=true.

## Testing infrastructure and tooling

Prefer existing tools/standard library; do not install dependencies without
authorization. Actual inventory and candidate decisions:
`docs/research/reliability/TESTING_TOOLING.md`. Use sympy (installed) for symbolic
checks; pytest and standard library now; Hypothesis/Z3/rapid/cargo-mutants are
recommendations requiring separate approval; Go test tools deferred until Go
source exists. Lightweight local alternatives now:
`reliability_gate.py`, `mutation_probe.py` (isolated detached temp git worktree;
never mutate active checkout), `score_reliability_benchmark.py`.

## Mutation testing

Use targeted mutation testing for high-risk components: comparison reversal,
off-by-one, removed legality checks, tile-count changes, blank scoring, player
perspective, score differential sign, probability normalization, removed search
branches, terminal evaluation, invalid cache reuse, omitted state restoration,
random-sampling distribution, pruning conditions, synchronization, tie-breaking.
Run only in isolated temporary workspaces; delete/restore only temp copies. Track
generated, detected, surviving, equivalent mutants and uncovered failure modes.
Do not optimize mutation score blindly; realistic consequential defects first. A
surviving meaningful mutant requires test improvement or explicit contract
explanation. Use `mutation_probe.py` for exact find/replace mutants.

## Independent oracles, property and metamorphic testing

Validate important components against independent truth where possible: simple
exhaustive move generator on small positions, deliberately slow reference,
exact enumeration of small tile distributions, hand-calculated scoring fixtures,
exhaustive endgame solver on tractable positions, independent probability
calculations, known identities, historical validated fixtures. Do not assume
Macondo/Quackle is infallible; when disagreements occur decide from rules/math/
independent evidence, never auto-match a reference bug. Maintain small verifiable
Scrabble edge-case positions.

Check invariants: tile conservation, valid rack sizes, legal board transitions,
blank semantics, scoring consistency, exchanges/passes, terminal scoring, valid
probability distributions (sum-to-one/non-negative), reproducibility under seeds,
state restoration after simulated moves, cache consistency, player-perspective
transformations, move-generation completeness on tractable positions. Test
metamorphic relations only after confirming validity under rules/semantics:
tile-order permutations, valid board transpositions, equivalent state encodings,
incremental vs full recomputation, optimized vs exhaustive on small cases. Do not
assume every symmetry preserves strategic value.

## Regression tests and post-edit verification

Regression tests are durable infrastructure. Do not delete a useful test because
it passed, weaken assertions to pass, or replace specific tests with broad
smoke tests. Before accepting a change inspect deleted test files, removed
assertions/tests, changed expected values, widened tolerances, new skips,
reduced coverage, modified benchmark conditions. Require specific technical
justification in `regression_test_changes`; run `reliability_gate.py audit-diff`.
Temporary diagnostic tests may be removed when durable equivalent exists or
limited purpose is documented. Preserve valuable regression tests discovered
during rejected experiments when applicable to baseline.

After the final material edit rerun applicable build, unit, regression,
integration, differential/property, static analysis, race detection for affected
concurrency, inspect final diff, confirm required tests remain present, and
confirm requirements matrix satisfied. Do not cite pre-final-edit tests as proof;
record verified revision/fingerprint (`verified_after_final_edit: true`). After
any repair, rerun affected gates.

## Evidence-backed claims

Use exact categories: `Unverified`, `Implemented`, `Compiles`, `Unit-tested`, `Regression-tested`,
`Independently verified`, `Experimentally promising`, `Statistically validated`,
`Inconclusive`. Do not interchange them. Exploration/mechanism-development records
may use `Unverified`, `Implemented`, `Compiles`, `Unit-tested`, `Experimentally
promising`, `Inconclusive`; `Regression-tested`, `Independently verified`,
`Statistically validated`, accepted/adopted flags and official seed blocks belong
to confirmation/promotion (or strict legacy records) and are rejected by
lightweight-stage validation. For each consequential claim record what was
verified, how, exact command/artifact, exit status, result, code revision, and
remaining limitations. No claim of test pass/completion/statistical validation
without evidence; if unavailable state unverified. Use
`reliability_gate.py check-record <record.json>` and templates
`exploration_record_template.json`, `mechanism_development_record_template.json`,
or `verification_record_template.json`.

## Scientific and mathematical reasoning compensation

Before consequential experiment state: hypothesis, competing explanations,
mechanism, primary outcome, controls, acceptance criterion, stopping rule,
budget, confounders, falsifying results. After execution evaluate original
hypothesis, alternatives, uncertainty, correlation vs causation, measurement
artifacts, benchmark overfitting, independent validation survival. Never
reinterpret post-hoc as confirmation; label exploratory.

For consequential math (Monte Carlo estimators, Bayesian opponent-rack inference,
tile probabilities, ISMCTS, variance reduction, win-probability, CIs, sequential
tests, Elo, bounds, calibration, RL objectives, sampling distributions) require:
explicit variables/assumptions; reproducible derivation/algorithm; dimensional/
range checks; boundary cases; independent numerical verification; exact small
cases where possible; sensitivity analysis. Use local symbolic/numerical tools
(sympy) rather than repeated assertions. Check independence/conditioning,
selection bias, leakage, double-counting, normalization, instability, bias,
invalid intervals, sign/perspective errors, extrapolation.

## Imperfect-information integrity

Verify no access to information unavailable to a real player: opponent racks,
future tile draws, hidden bag ordering, simulation state, cached evaluations,
training labels, benchmark fixtures, endgame assumptions, shared RNGs, opponent
policy evaluation. Distinguish legitimate inference from hidden-state access;
ensure all compared imperfect-information algorithms operate under equivalent
information constraints. Any strength gain from leakage is invalid.

## Independent review, adversarial witness, correlated errors

Separate implementation from review for material changes. Use existing OpenCode
fresh-context session/subagent (do not switch main off DeepSeek; no paid model;
same model is not independent expert). Reviewer packet: specification,
invariants, final diff, relevant callers, existing test evidence, acceptance
criteria, source access; do not include implementer's full reasoning transcript;
do not frame as confirmation. Reviewer returns structured findings: severity,
location, violated requirement/invariant, concrete failure scenario,
reproduction, evidence, confidence, proposed correction. Reproduce consequential
findings deterministically before repairing; allow clean patches to pass; do not
invent defects.

For high-risk changes, run separate adversarial witness search for counterexamples
where requirement violated, test passes on wrong behavior, benchmark misleading,
numerical instability, wrong pruning, invalid cache, concurrent corruption, or
hidden-info dependence. Require reproducible failing test/calculation/invariant
for consequential rejection. If no failure, report tested scope and remaining
uncertainty; never call it proof of universal correctness.

Reduce correlated errors via independent specs, different solution strategies,
exact small-case oracles, deterministic checks, mutation/property tests,
fresh-context review, independent sources, free-model/cross-model review only when
authorized/verified billing route. Never use paid API; never assume model
diversity guarantees correctness. If no alternative model, deterministic
verification + fresh-context review.

## Architecture, scope, maintainability

Major architectural change requires competing designs including existing
architecture; evaluate expected playing-strength gain, correctness risk,
complexity, memory, search throughput, implementation cost, maintainability,
integration/experimental cost, reversibility, evidence. Prototype/controlled
experiments resolve uncertainty; do not replace mature subsystem for
sophistication or optimize non-bottlenecks.

Before editing identify intended files/components, required interface changes,
expected behavior changes, unchanged components. After editing inspect diff for
unrelated refactor, unexpected API changes, telemetry/default/benchmark changes,
removed invariant comments, deleted tests, unnecessary dependencies/formatting.
Legitimate supporting changes allowed with clear justification; keep changes
isolated/reversible.

Evaluate algorithmic clarity, explicit invariants, appropriate abstraction, error
handling, mutable state ownership, concurrency semantics, numerical stability,
resource lifecycle, dependency complexity, reproducibility. Avoid both needless
abstraction and large duplication; specialized perf code must document reason and
retain correctness tests; do not refactor stable code without benefit.

## Failure recovery, event guidance, completion gates

On tool failure inspect actual error, verify filesystem/process state, classify
transient/deterministic/assumption error, take targeted recovery, verify recovery.
Do not repeat identical failing command, silently bypass verification, truncate
errors/suppress exit codes; use dedicated edit tools; batching shell preserves
individual status/failures. Long commands: record process identity/output/expected
duration/completion criteria.

Prefer event-triggered concise reminders over large static checklists: code
modified without verification; tests deleted/weakened; verification failed; edit
failed; repeated identical tool errors; huge tool output; scope expansion;
completion with stale evidence/unresolved requirement; experiment acceptance
without stats; math claim without verification; repeated closed-failure
investigation; unbounded review/repair. Least intrusive effective intervention;
no injection when healthy; cap repeated reminders; escalate strategy if repeated
rule fires. Do not invent unsupported hooks.

Experiment-level gates (do not rely on model memory): exploration/development
require sufficient provenance for what was investigated/observed/uncertain and
any claimed code/test result; confirmation completion requires reproducible
config, revision, correctness checks, preserved raw results, statistical
analysis, explicit outcome, updated state; promotion additionally requires
final-revision verification, requirements coverage, test-discrimination evidence,
diff audit, independent/adversarial review per risk, and adoption artifacts.
Before a strength claim require statistical acceptance. Use `reliability_gate.py`
and the stage-appropriate record artifact; never relabel exploratory evidence as
confirmation to bypass these gates.

Persistence integration: completing an experiment/implementation/phase does not
authorize stopping the research program; use `persistent-research-execution` for
continuation/recovery decisions. Do not add large permanent reliability or
persistence prompts; keep durable evidence in files and resume same session via
native goal/supervisor when authorized.

## Bounded repair and local benchmark

Default: implement -> verify -> review -> reproduce consequential findings ->
repair confirmed defects -> rerun affected verification -> accept/reject/defer.
Do not modify working code for speculative review comments; stop when criteria
met; quarantine unresolved high-risk defects, preserve validated baseline,
record limitations; don't let one experiment consume program.

Small local benchmark: `docs/research/reliability/benchmark_cases.json` (defective
and clean controls) + `score_reliability_benchmark.py`; use held-out variants;
measure correct implementation, defect detection, false positives, test
discrimination, regression retention, verification compliance, repeated work,
unnecessary changes, allowance, time; compare workflow vs proposed intervention;
keep small; no frontier-equivalence claims.

## Context/caching and subscription constraints

Reuse existing context protocol; avoid large permanent prompt; prefer concise
project instructions, on-demand skills, event reminders, compact review packets,
local deterministic checks, structured artifacts, targeted retrieval, isolated
review only when justified. Track reliability overhead allowance; measure whether
it reduces rework/invalid experiments. Use least expensive adequate verification.
Preserve DeepSeek High; do not auto-raise to Max. All inference must be included
OpenCode Go subscription or authorized free models; never enable paid fallback,
credits, API keys, external inference, direct provider billing; do not assume
third-party plugin inherits Go auth; verify any cross-model billing route.

## Persistent records and references

Reuse existing research infrastructure. Maintain concise records in
`docs/research/reliability/RELIABILITY_RECORDS.md` for observed failure modes,
interventions, verification policies, matrices, mutation findings, review
findings, reproduced counterexamples, false-positive reviews, verification
failures, benchmark results, limitations. Detailed checklists and review packet
template: `references/checklists.md`; do not duplicate documentation.

Subordinate skills: `systematic-debugging`, `experimental-design`,
`statistical-analysis`, `statistical-power`,
`hypothesis-generation`, `scientific-critical-thinking`, `peer-review`,
`scrabble-search-and-opponent-modeling`, `continuous-context-management`.

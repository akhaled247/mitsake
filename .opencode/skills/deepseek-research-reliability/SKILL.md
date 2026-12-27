---
name: deepseek-research-reliability
description: >-
  Stage-proportional reliability and verification guidance for Mitsake:
  evidence-backed claims, discriminating tests, independent oracles, property/
  metamorphic and mutation checks, imperfect-information integrity, regression
  retention, post-edit verification, bounded adversarial review, and scientific
  math checks. Load for consequential implementation, experiments, correctness
  failures, or review/acceptance. Never overrides AGENTS.md/CONSTRAINTS.md or
  enables paid inference/plugins.
license: MIT
metadata:
  version: "2.0"
  updated: "2026-12-27"
---

# DeepSeek research reliability (Mitsake)

Treat model output as fallible. Use external evidence, reproducible computation,
discriminating tests, and explicit uncertainty rather than confidence or volume.
Passing a test is not proof of correctness; self-review is not independent
verification; a positive experiment is not a validated strength claim.

## Stage-proportional application

Read [`docs/research/METHODOLOGY.md`](../../../docs/research/METHODOLOGY.md) when
the stage or claim matters.

- **Exploration:** lightweight provenance; informal, adaptive, expensive, or
  explicitly isolated privileged diagnostics are allowed. Targeted correctness
  checks apply only to code you claim runs. No confirmation requirements.
- **Mechanism development:** lightweight record; verify changed surface and
  interactions proportionally. Development evidence is not independent
  confirmation.
- **Confirmation / promotion:** the full existing rigor applies: prospective
  criteria, fixed candidate/config, fresh independent seeds, matched conditions,
  audits, statistical uncertainty, requirements traceability for material engine
  changes, and independent/adversarial verification as risk requires.

Mechanical provenance, seed lifecycle, and record validation are available
through [`docs/research/SUPPORT_MANIFEST.md`](../../../docs/research/SUPPORT_MANIFEST.md);
do not re-implement them by hand. `reliability_gate.py check-record` is
stage-aware and rejects confirmation/promotion bypass in lightweight records.

## Verification by claim and risk

Use the smallest adequate check for the claim being made:

| Claim/risk | Minimum evidence |
| --- | --- |
| Observation / idea | Named artifact/provenance; uncertainty stated; no strength claim |
| Small isolated implementation | Focused tests on changed surface, diff inspection, reproducible record |
| Material algorithmic/search/eval change | Requirements-to-test matrix, discriminating tests, differential/property checks, post-edit verification, review appropriate to risk |
| Confirmation / promotion / foundation-critical change | Full route-required tests, independent oracles/exact small cases, audit and adversarial review, preserved raw artifacts, final-revision verification |

Do not skip tests, delete useful tests, weaken assertions/tolerances, or change
benchmark conditions to get green. If a test changes, explain the technical
reason. Run checks after the final material edit; cite only evidence that matches
the verified revision/artifact.

## Tests that discriminate

For a material change, name plausible wrong implementations and verify that the
test distinguishes them from the correct one. Useful tools:

- independent small oracles, hand-calculated fixtures, exhaustive enumeration on
  tractable cases, and exact identities;
- property/metamorphic checks after validating the relation (tile conservation,
  atomic transitions, legal action parity, state restoration, perspective/sign,
  distribution normalization, permutation/encoding invariants);
- targeted mutation probes in an isolated temporary workspace (never mutate the
  active checkout); realistic consequential mutants before cosmetic ones;
- known-answer and corruption tests for analysis/statistical tooling.

Do not trust a test that cannot fail for the alleged bug. Preserve valuable
regression tests. Record the command/artifact/result/revision for consequential
verification.

## Evidence-backed claims

Use distinct categories: `Unverified`, `Implemented`, `Compiles`,
`Unit-tested`, `Regression-tested`, `Independently verified`,
`Experimentally promising`, `Statistically validated`, `Inconclusive`.
Exploration/development may use the non-confirmatory categories; confirmation/
promotion claims need the corresponding evidence. Say what was verified, how,
on which revision, and what remains uncertain. Missing evidence remains
`Unverified`.

## Scientific and mathematical integrity

- Before a consequential experiment, state the hypothesis, competing
  explanations, mechanism, primary outcome, controls, stopping/decision rule,
  budget, and what would falsify it. After execution, separate original
  hypothesis, alternatives, uncertainty, and post-hoc exploration. Never
  relabel development as confirmation.
- For math/statistics (Bayes/EV/CVaR/EVSI, sampling, CIs, sequential tests,
  calibration, Elo, RL objectives), check assumptions, units, sign/perspective,
  edge cases, normalization, conditioning, and sensitivity. Use SymPy/NumPy or
  exact rational tools where helpful; verify numerical claims rather than
  asserting them.
- **Imperfect information:** no opponent rack, hidden bag/order, future outcome,
  simulation state, cached answer, or benchmark label unavailable to a real
  player may enter a playable decision, training label, or confirmation claim.
  Legitimate inference from public history is fine; leakage is invalid even if
  it improves a metric. Privileged diagnostics require explicit isolation.
- Watch for correlated errors: independent specs/oracles, different solution
  routes, deterministic checks, mutation tests, and fresh-context review reduce
  shared blind spots. Same-model review is not independent expert proof.

## Review and bounded repair

For material/high-risk work, separate implementation from review with a bounded
packet: specification, invariants, final diff, relevant callers, existing test
evidence, acceptance criteria. Do not include the implementer's whole reasoning
transcript; ask for concrete failure scenarios and reproduction. Reproduce
consequential findings before repairing; do not rewrite working code for
speculative style comments. Stop when the claim's criteria are met; record
remaining limitations.

For failures: inspect the actual error/state, classify transient vs deterministic
vs assumption error, make a targeted recovery, and do not repeat an identical
failing command blindly. Long-running work should record process identity,
output path, expected duration, and completion criteria.

## Context discipline

Load this skill only for consequential verification/review/math/correctness
work. Keep raw logs on disk and read bounded summaries. Do not paste large
checklists into prompts or let verification ceremony displace engine progress:
the purpose is trustworthy improvement, not maximal documentation.

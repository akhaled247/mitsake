# Mitsake stage-aware research methodology

**Authority:** owner reform directive 2026-12-27 (scientific exploration and
harness reform). This file is the single authoritative description of research
stages. It supplements `AGENTS.md`, `CONSTRAINTS.md`, `TASK.md`, the live
checkpoint, and route skills; it does not relax production/adoption/seed/
correctness gates. Where older skill prose conflicts with this stage-aware
contract, this contract and the updated tools win.

**Governing principle:** *be permissive about discovery, demanding about
evidence, and strict about promotion.*

## 1. Four stages

Every research activity must be identifiable by stage before substantial work
or claims. Stage is recorded on the artifact/record (`research_stage`) and is
not inferred after seeing favorable results.

| Stage | Purpose | Minimum record / provenance | Not required at this stage | Forbidden claims / actions |
| --- | --- | --- | --- | --- |
| **Exploration** | Discover opportunities, anomalies, hypotheses, upper bounds, and candidate mechanisms | Unique ID; question/anomaly; what was probed/investigated; observations; uncertainty; artifacts/commands/environment; next question | Formal preregistration, statistical significance, minimum n/power, production clock compliance, immediate champion superiority, comparative confirmation panel | Strength/adoption claim; calling a proxy result competitive; consuming/reserving official confirmatory seeds; promoting defaults |
| **Mechanism development** | Turn an observation into a credible, realizable mechanism; test why/where it works/fails | ID; mechanism hypothesis; assumptions; iterative changes; observations/ablations/interactions; timing/feasibility/cost observations; unresolved uncertainties; artifacts; next step | Fixed confirmatory analysis plan, significance/power gates, production timing pass, fresh independent confirmation panel | Confirmation/strength claim from development data; adoption/default change; claiming independent held-out evidence |
| **Confirmation** | Establish whether a sufficiently specified candidate gives genuine improvement under valid competitive conditions | Prospective design/preregistration; frozen candidate/config identity; baseline/controls; matched rules/lexicon/hardware/workers/time; fresh independent seed block; outcome-excluding audits; prospective analysis/stopping/no post-result criterion changes; statistical uncertainty; raw artifacts; reliability record | Nothing additional imposed by exploration/development records | Retroactively reusing development data as independent confirmation; tuning on confirmation; post-result gate changes; stage misclassification |
| **Promotion** | Safely integrate demonstrated improvements into production | All confirmation requirements + existing `champion-promotion` adoption criteria, correctness/regression/native/backend/timing/integration evidence, `CHAMPION_REGISTRY.md`/`DECISION_LOG.md`, owner/authorization rules, full route-required validation | Nothing relaxed by exploration freedom | Default change without adoption authority; weakening tests/thresholds; bypassing seed/identity/correctness gates |

### Stage transitions

- Exploration → mechanism development when an observation is specific enough to
  test causally/mechanistically. A separate preregistration is not required yet.
- Mechanism development → confirmation only when the candidate, mechanism,
  controls, evaluation conditions, primary metric, stopping/analysis plan, and
  computational/clock conditions are sufficiently specified and prospective.
  Development data can motivate confirmation but never counts as independent
  confirmation.
- Confirmation → promotion follows the existing strict adoption path. A
  confirmation failure closes only that candidate/configuration on the tested
  conditions; it is not automatic proof that the underlying mechanism family is
  exhausted.
- Re-entering exploration/development after a failure requires a material change
  (see §4), not retuning the same failed configuration on the same cohort.

## 2. Stage-specific scientific rules

### Exploration

Allowed without confirmatory prerequisites: adaptive hypothesis revision; small
or informal diagnostics; unusual positions/observations; revisiting previously
unsuccessful directions; combining mechanisms; prototype alternative
architectures; explicitly isolated privileged-information oracles; theoretical
upper bounds; computational recoverability/feasibility probes; analyses on
development data. Use clearly labeled exploratory/local fixtures or local
diagnostic seeds; do not reserve official ledger blocks or present a panel as
confirmatory. Record observations and uncertainty honestly; an exploratory
finding raises a question/opportunity, not a competitive claim.

### Mechanism development

Use lightweight records and iterative probes: ablations, parameter/activation
studies, interactions, alternative representations, mathematical analysis,
progressive cost/feasibility evaluation. An initially expensive mechanism may
continue if it shows substantial recoverable value and a plausible optimization
or conditional-activation path; record timing/cost and the path, and do not call
it production-ready. Prototype implementation must still observe public-
information, restricted-asset, and state-integrity boundaries; production
correctness/regression gates still apply at promotion.

### Confirmation

Preserve all existing rigorous requirements: prospective preregistration;
configuration/source identity; valid controls; matched opponent/lexicon/rules/
hardware/workers/time; fresh independent seeds via `docs/plan/benchmark-seeds.md`;
outcome-excluding audits; statistical analysis with uncertainty; no peeking,
tuning, or criterion changes after outcomes; raw artifact preservation;
independent verification. Choose criteria appropriate to the scientific
question and specify them before confirmatory outcomes. Confirmation reuse of
development outcomes/seeds is contamination and invalid.

### Promotion

Preserve existing production acceptance requirements and authority. Exploration
and development freedom never relaxes production standards. Promotion requires a
valid confirmation artifact plus the existing `champion-promotion`,
correctness/regression/native/backend, timing, integration, and ownership rules.

## 3. Anti-bypass / stage-misclassification safeguards

- Stage labels are declared prospectively and validated by tools:
  `reliability_gate.py check-record` routes exploration/development records to
  lightweight provenance validation and confirmation/promotion records to the
  strict existing checks. A lightweight-stage record containing confirmation
  statistics, accepted/adopted/promotion flags, official seed blocks, or
  strength-level claims fails validation.
- A record without `research_stage` (historical/legacy) is treated as
  confirmation-style strict validation by `check-record`.
- Any claim of statistically validated strength, competitive confirmation,
  adoption, default change, or official seed use triggers the strict
  confirmation/promotion requirements regardless of a stage label.
- Admission checks (`foundation_guard.py admission`) may run in explicit
  exploration/development mode with minimal diagnostic fields, but cannot admit
  production-integration/external evidence levels; active experiment
  restrictions and integrity boundaries still apply.
- Confirmatory evidence must not be contaminated: result/records claiming
  statistical validation require preregistration, fresh independent validation
  seeds, no reuse/overlap with development seeds, and no held-out conditioning.
- Tools, reviewers, and records must preserve original outcome labels. Do not
  rewrite a closed result as accepted/rejected differently to bypass a gate.

## 4. Failure interpretation and reconsideration

Historical verdicts are preserved verbatim. Add a separate retrospective
interpretation with provenance; distinguish at least:

- ineffective mechanism under the tested conditions;
- unsuccessful implementation/activation defect;
- unreliable/unvalidated evaluation proxy;
- insufficient statistical power/inconclusiveness;
- insufficient activation;
- computational/clock infeasibility (current implementation only);
- foundational contamination/invalid conditions;
- objective/distribution/config mismatch;
- missing complementary mechanism;
- unresolved scientific question.

A failed promotion/disposition closes the **candidate/configuration on the tested
cohort/conditions**, not the underlying scientific question by default. Reserve
"research-direction exhaustion" for sufficiently strong, appropriately scoped
evidence. A new investigation is justified by a **material difference**, e.g.:

- different representation/information state/objective/utility;
- different evaluator/search architecture or training distribution;
- different activation/conditional regime or combination with a complementary
  mechanism;
- corrected foundation/integrity defect;
- different computational allocation or approximation/optimization;
- genuinely new evidence/held-out conditions not used to motivate the change.

Record what differs from the failed attempt and why the old failure may not
apply. Repeating an unchanged failed configuration on the same cohort is not
reconsideration; it needs no new official confirmation spend without new
development evidence and a new registered route. Historical failures remain
valid evidence about exactly what was tested.

## 5. Independent hypothesis generation and knowledge retrieval

At exploration/synthesis boundaries, generate candidate mechanisms before
loading detailed historical conclusions. Give the hypothesis generator neutral
architectural facts, current capabilities, constraints, and observations first;
then retrieve historical evidence selectively to confront the candidates.
Record whether historical evidence was seen before/after proposal generation.
Use `research_evidence.py search/related/closed`, `scientific_support.py
briefing/family/card/reconsider`, and `discovery_tools.py transfer-search` for
bounded retrieval. Retrieved failures should report candidate/cohort scope and
reconsideration conditions, not just "closed". Retrieve contradictory evidence
during synthesis and confirmation.

## 6. Proxies, recoverable value, and cost

- Distinguish diagnostic metrics from validated predictors of competitive
  strength. Proxy screens are useful when their predictive validity is supported;
  uncertain proxy failure is conditional evidence, not automatic mechanism
  abandonment. Proxy success motivates confirmation, not a strength claim.
- Before committing to expensive implementations, investigate magnitude/location
  of recoverable value: representative traces, oracle comparisons, counterfactual
  analysis, theoretical bounds, candidate-omission/evaluator/search/opponent/
  allocation diagnostics. Separate theoretical upper bounds from realistically
  attainable gains and overlapping sources. Use deterministic support tools for
  census/power/decision-loss summaries.
- Exploration/development may exceed production timing; record cost and possible
  optimization/conditional activation. Confirmation must satisfy production
  timing/compliance requirements; promotion must meet all existing gates.

## 7. Privileged information and integrity isolation

Privileged-information diagnostics (hidden racks/bag/outcomes, simplified
environments, hypothetical interventions) are allowed only in explicitly
isolated exploration/mechanism-development studies, labeled with
`privileged_information: true` and isolation/diagnostic-only scope. They may not
enter playable production decisions, confirmation strength claims, training
leakage, or default changes. All public-information and restricted-asset rules
remain.

## 8. Resource, record, and automation contract

- **Storage:** reuse existing vault experiment artifacts and
  `docs/research/reliability/records/`; lightweight exploration/development
  records use the templates `exploration_record_template.json` and
  `mechanism_development_record_template.json` and are validated with
  `reliability_gate.py check-record <file>`. Promotion/confirmation retain
  `verification_record_template.json` and requirements matrices.
- **Proposals:** `discovery_tools.py validate-proposal --stage
  exploration|mechanism_development|confirmation` validates proportional
  contracts; confirmation defaults to the full strict contract.
- **Evidence/retrieval:** `scientific_support.py reconsider <ID>` / `card <ID>`,
  `research_evidence.py related/closed/search`, and existing transfer library.
- **Admission:** `foundation_guard.py admission` honors explicit
  `research_stage`: exploration/development are diagnostic/lightweight and
  cannot admit production/external ranks; confirmation/promotion retain strict
  identity/comparator/clock/statistical/seed/provenance checks.
- **Validation:** focused changed-surface checks for exploration/development;
  route-required full validation before retaining/promoting production per
  `CONSTRAINTS.md`.
- **Context overhead:** keep this file and record templates concise; load skills
  selectively; do not paste this document into prompts or duplicate it across
  agents. Reference paths instead.

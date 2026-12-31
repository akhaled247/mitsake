# Mitsake stage-aware research methodology

**Authority:** owner operating-model directive and `AGENTS.md`. This is the
concise four-stage contract; detailed helpers are discoverable through
[`SUPPORT_MANIFEST.md`](SUPPORT_MANIFEST.md). It does not relax correctness,
authorization, seed, or production boundaries in
[`../CONSTRAINTS.md`](../CONSTRAINTS.md).

**Governing principle:** *be permissive about discovery, demanding about
evidence, strict about promotion.* The harness handles mechanical provenance,
seed lifecycle, retrieval, and validation so you can focus on scientific and
engineering judgment.

## Stages

Declare the stage prospectively on artifacts/records (`research_stage`). Let the
support tools capture revision, environment, artifact hashes, and timestamps
where possible; supply only the scientific intent and uncertainty they cannot
infer.

| Stage | Purpose and freedom | Minimum sufficiency | Not required / forbidden |
| --- | --- | --- | --- |
| **Exploration** | Discover opportunities, anomalies, mechanisms, bounds, and better questions. Adaptive hypotheses, unusual or failed ideas, combined mechanisms, alternative architectures, informal prototypes, expensive recoverable-value probes, and explicitly isolated privileged diagnostics are welcome. | Lightweight identifiable record: ID, question/anomaly, what was probed, observations, uncertainty, artifacts/provenance. `harness_support.py capture` fills the mechanical fields. | Formal preregistration, significance/power, minimum n, production timing, or immediate champion superiority are **not** required. Do not claim strength/adoption or reserve official seeds. |
| **Mechanism development** | Refine why/where/how a mechanism works: implementation, interactions, ablations, math, cost, feasibility, and optimization. Coupled changes and iterative prototypes are allowed. | Lightweight mechanism hypothesis, working assumptions, investigation, observations, uncertainties, artifacts/provenance, and next step. Record a **material difference** when reconsidering prior failures. | No fixed confirmatory analysis plan, power gate, production timing pass, or independent confirmation claim. Do not claim confirmation/adoption. |
| **Confirmation** | Establish whether a sufficiently specified candidate genuinely improves competitive play under valid conditions. | Prospective criteria; frozen candidate/config; controls; matched rules/lexicon/hardware/workers/time; fresh independent official seeds; audits; statistical uncertainty; preserved raw artifacts; no changes after seeing outcomes. | Development data never counts as independent confirmation; never tune/peek on confirmation, reuse development seeds, or change criteria post-result. |
| **Promotion** | Safely integrate a demonstrated improvement into production. | All confirmation evidence plus existing correctness/regression/native/timing/integration and champion-adoption criteria/authority. | No default change without adoption authority; no test/threshold weakening. |

Stage transitions are judgment calls: exploration becomes development when an
observation is specific enough to test mechanistically; development becomes
confirmation only when the candidate and prospective evaluation are sufficiently
specified. Return to exploration/development after a failed candidate only with a
material difference, not by retuning the same configuration on the same cohort.

## Failure interpretation and reconsideration

Historical verdicts are preserved verbatim. A failed candidate/configuration on
tested conditions is **not automatic proof that an underlying mechanism is
exhausted**. Distinguish implementation/activation defects, unreliable proxies,
insufficient power, computational limits, foundational contamination, objective
or distribution mismatch, missing complementary mechanisms, and unresolved
questions. Record a material difference such as:

- different representation, information state, objective, or utility;
- different evaluator/search architecture or training distribution;
- different activation regime or combination with a complementary mechanism;
- corrected foundational/integrity defect;
- different computational allocation, approximation, or optimization;
- genuinely new evidence or held-out conditions not used to choose the change.

Original evidence and outcome labels remain intact. Retrieve historical context
with `scientific_support.py card|reconsider` or `research_evidence.py related|closed`;
do not treat the archive as a blacklist. Generate competing hypotheses before
loading detailed historical conclusions when anchoring is a risk, then confront
them with available evidence and contradictions.

## Anti-bypass and integrity

- `reliability_gate.py check-record` routes explicit exploration/development
  records to lightweight provenance validation and explicit confirmation/
  promotion (or legacy records without a stage) to the existing strict checks.
  A lightweight record carrying confirmation statistics, official seed blocks,
  strength-level claims, accepted/adoption flags, or a confirmatory outcome fails.
- Confirmation claims require fresh independent validation seeds with no
  development/validation overlap or held-out contamination.
- `discovery_tools.py validate-proposal --stage ...` is stage-proportional and
  defaults to the strict confirmation contract. `foundation_guard.py admission`
  enforces active restrictions and blocks production/external evidence ranks in
  lightweight stages.
- Privileged information (hidden racks/bag/outcomes, simplified environments,
  hypothetical interventions) is allowed only in explicitly isolated
  exploration/development and never enters production decisions, training
  leakage, or confirmation evidence. All public-information, restricted-asset,
  and state-integrity boundaries remain.
- Stage labels never justify bypassing confirmation or promotion. Do not rewrite
  historical dispositions or fabricate provenance/causal intent. Never use
  stage misclassification to bypass gates; validators and independent review
  reject it.

## Proxies, recoverable value, and cost

Proxy screens and diagnostics are useful evidence but are not automatically
valid predictors of playing strength. Proxy failure is conditional evidence
about the tested setup; proxy success motivates confirmation, not a strength
claim. Before expensive implementation, estimate where recoverable value lies
(traces, oracle/counterfactual bounds, decision-loss diagnostics) and separate
theoretical from realistically attainable gains. Expensive exploration may
exceed production time if cost, recoverability, and a possible optimization or
conditional-activation path are recorded; there is no fixed 2,000 ms per-move
cap on development/search, and historical 2,000 ms panels are historical
evidence rather than a universal ceiling. Confirmation and promotion still
require matched/disclosed fair clocks and resource budgets.

## Evidence and automation

- Lightweight records may live in `docs/research/reliability/records/` or a
  named vault/artifact location; use `harness_support.py capture` or the
  templates in `docs/research/reliability/` when helpful. Capturing evidence is
  not required for every activity — only for claims/decisions that need it.
- Official seeds use the `seed-reserve` / `seed-transition` lifecycle through
  `harness_support.py`; read-only lookup remains available in
  `research_evidence.py ledger`.
- Confirmation/promotion retain the existing verification record/matrix and
  admission artifacts; support tools capture routine provenance, not scientific
  judgment.
- Keep durable artifacts on disk and retrieve bounded summaries. Productivity is
  measured by competitive progress and honest knowledge, never by record count.

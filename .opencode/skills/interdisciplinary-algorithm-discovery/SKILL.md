---
name: interdisciplinary-algorithm-discovery
description: >-
  Project-local protocol for interdisciplinary reasoning, first-principles
  mathematical reformulation, cross-domain technique transfer, selective
  literature discovery, automated local algorithm search, and event-triggered
  strategic reconsideration when Mitsake research stagnates. Load only at a
  major direction choice, fundamental bottleneck, diminishing-returns trigger,
  repeated rejection of related hypotheses, substantial architecture proposal,
  or strategic synthesis boundary; never for routine code edits or every
  experiment. Supplements scrabble-autonomous-research,
  deepseek-research-reliability, scientific-brainstorming, and route gates.
license: MIT
metadata:
  version: "1.0"
  installed: "2026-12-26"
---

# Interdisciplinary algorithm discovery (Mitsake)

This skill improves the quality of **new research directions**. It does not
replace the autonomous research loop, reliability gates, statistical acceptance,
seed rules, or champion-promotion criteria. Never edit engine source, promote a
default, or bypass a gate from this skill. It adds a bounded divergent/creative
step and deterministic mathematical/transfer checks.

Detailed project protocol and evidence:
`docs/research/discovery/PROTOCOL.md`, `CAPABILITY_AUDIT.md`,
`EXTERNAL_RESOURCES.md`, `TRANSFER_LIBRARY.md`.

## 1. Activation (selective; not every cycle)

Activate only when at least one condition holds:

- Starting a new major research direction or substantial architectural change.
- A fundamental algorithmic bottleneck or unexplained failure persists.
- `discovery_tools.py triggers` reports a stagnation signal at the next safe
  boundary (no accepted improvement in recent window, repeated no-advance,
  signal non-replication, direction concentration, diagnostic drift).
- Investigating an unfamiliar mathematical problem/representation.
- Repeated rejection of related hypotheses or diminishing experimental returns.
- A relevant external technique/paper is encountered and needs transfer analysis.
- A scheduled strategic synthesis boundary to rebalance the portfolio.

Do **not** load for routine bug fixes, standard benchmark runs, formatting, or
small parameter changes. Do not interrupt or cancel an in-flight job to use it.

## 2. Divergent phase (generate before evaluating)

At one bounded session (budget it explicitly; default ≤20% of one reasoning
turn and no engine runs unless separately authorized by the active stage):

1. Restate the bottleneck from evidence, not from the current implementation.
   Generate candidates **before** loading detailed historical conclusions; use
   neutral architectural facts/constraints, then retrieve historical evidence
   selectively to confront hypotheses (`research_evidence.py`,
   `scientific_support.py briefing/family/card/reconsider`) and record whether
   history was seen before/after generation.
2. Generate at least 4 genuinely different candidate mechanisms/observations
   when that helps (not a rigid quota for every note). Include a first-principles
   reformulation, a transfer candidate, a challenge to an inherited assumption,
   and an option to eliminate rather than tune the bottleneck; consider
   complementary mechanisms whose combination may resolve a shared limitation
   and materially different architectures/representations.
3. Record each as an **idea/observation**, not a finding. Do not suppress
   unusual ideas yet. Preserve unexpected observations for follow-up.
4. Only then search literature/transfer records and reopen one generation round
   if the search changes assumptions. Avoid anchoring on the first proposal.
   Historical failures remain valid for tested conditions; distinguish
   candidate/cohort closure from mechanism exhaustion and record material
   differences for reconsideration.

## 3. Convergent evaluation (stage-proportional)

Match validation depth to stage and claim:
- **Exploration:** a lightweight hypothesis/observation plus next useful probe
  is sufficient; no confirmation math contract required. `validate-proposal
  --stage exploration` validates minimum structure and flags optional fields.
- **Mechanism development:** require a mechanism hypothesis, working assumptions,
  a probe/test plan, observations, uncertainties and material differences for
  reconsideration; use `--stage mechanism_development`. Deeper transfer/math
  contracts are needed when a cross-domain/mathematical claim is relied upon.
- **Confirmation/promotion:** require the full structured transfer contract
  (if cross-domain) and first-principles contract: explicit variables,
  assumptions, objective, constraints, derivation/predictions, independently
  checkable expected outcomes, and prospective design. `validate-proposal`
  defaults to this strict contract (`--stage confirmation`).

For expensive mechanisms, document recoverable value, cost observations, and a
plausible optimization/conditional-activation path instead of rejecting before
understanding value. Reject unsupported speculation or superficial analogy, but
keep a short record of why and what fresh evidence/material difference would
reopen it.

## 4. Mathematical and computational tooling

Use deterministic local tools before relying on mental arithmetic:

- `docs/research/discovery/tools/discovery_tools.py`
  - `triggers`: stagnation scan of `docs/research/EXPERIMENTS.jsonl` (read-only).
  - `validate-proposal --file X.json [--stage exploration|mechanism_development|confirmation] [--require-transfer]`: stage-proportional contract; default strict confirmation. Historical reappraisal/negative-result interpretation follows `docs/research/METHODOLOGY.md` and `scientific_support.py reconsider <ID>` (candidate/cohort closure ≠ mechanism exhaustion).
  - `bayes --file X.json`: exact rational posterior for finite hypotheses.
  - `ev --file X.json`: exact expected value / lower-tail CVaR.
  - `evsi --file X.json`: exact value of sample information (EVSI) for a finite
    signal channel.
  - `transfer-search --query "..."`: bounded retrieval from the local library.
- Already installed and usable: SymPy 1.14.0 (symbolic algebra/derivations),
  NumPy 2.5.5 (numeric checks), NetworkX 3.7 (graphs/small MDPs), mpmath 1.3.0.
- Not installed (do not install without authorization): SciPy, Z3, OR-Tools,
  Hypothesis, pandas, statsmodels, PyMC, JAX. Do not use paid APIs.

Mathematical formulation prompts: belief state, POMDP, expected utility/win
probability, Bayesian posterior, conditional sampling, sequential decisions,
value of information, risk-sensitive optimization, compute-budget allocation,
variance reduction, approximation/bounds, combinatorial enumeration, statistical
learning. See `references/mathematical-reformulation.md`.

## 5. Stagnation, portfolio, and knowledge transfer

- Run `discovery_tools.py triggers` at cycle boundaries. Triggers are evidence
  for reconsideration, **not** a reason to restart the session. Continue any
  in-flight experiment; at the next safe boundary run this bounded protocol.
- Default exploratory portfolio heuristic (adapt from evidence, not a quota):
  ~50% established promising approaches, ~25% new algorithms, ~15%
  interdisciplinary/literature discovery, ~10% strategic synthesis. Record the
  chosen allocation and rationale in the existing roadmap/state overlay, not a
  new parallel ledger.
- Record only verified, actionable external techniques in
  `docs/research/discovery/transfer_library.jsonl` (append-only) and summarize
  new rows in `TRANSFER_LIBRARY.md`; link existing `LITERATURE.md`,
  `CROSS_GAME_INSIGHTS.md`, `STRENGTH_CROSS_DISCIPLINE_NOTES.md`, and closed
  experiment IDs. Retrieve selectively with `transfer-search`; never inject the
  whole library.

## 6. Automated algorithm discovery (local-first)

Use LLM reasoning for proposing representations, mutations, and interpreting
results. Use deterministic local programs for bulk evaluation/selection. Before
any evolutionary/program-search experiment, define: objective function, cheap
reproducible evaluator, candidate representation, correctness constraints,
independent validation split, and overfitting protection. Generated candidates
must pass existing correctness and research acceptance gates; they never enter
production engine or default directly.

## 7. Literature and independent perspectives

- Use existing `paper-lookup`/`literature-review` capabilities or OpenAlex/
  Crossref/arXiv/Semantic Scholar APIs with bounded queries; search concepts
  (e.g. adaptive simulation allocation, belief-state inference, ranking and
  selection) not only "Scrabble". Record query/date/identifier, distinguish
  abstract/paper claims from verified reproduction, dedupe and link existing
  records. Do not claim novelty from a quick empty search.
- For consequential stalled or subtle mathematical problems, a **fresh-context
  independent perspective** can be useful if expected benefit justifies cost:
  give the independent reviewer the problem statement and evidence *without* the
  original proposal to reduce anchoring; use the same authorized model, no paid
  fallback, and bounded prompt. Not for routine experiments. Existing
  `deepseek-research-reliability` fresh-context review remains the model for
  verification, not a competing session.

## 8. Existing authority and stop rules

All `AGENTS.md`, `CONSTRAINTS.md`, `docs/research/METHODOLOGY.md`, `TASK.md`,
`AGENT_CURRENT.md`, `scrabble-autonomous-research`, seed lifecycle,
preregistration (for confirmation/promotion), integrity, champion-promotion,
and statistical acceptance gates remain binding. Exploration/mechanism-development
freedom never relaxes confirmation/promotion safeguards and never authorizes
engine edits from a side harness session, paid inference, executable plugins,
dependency installs, seed reuse, or interrupting the main research thread.
Deliver findings only as concise evidence-updates at safe boundaries.

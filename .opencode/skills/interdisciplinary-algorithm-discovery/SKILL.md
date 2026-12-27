---
name: interdisciplinary-algorithm-discovery
description: >-
  Project-local creative and analytical toolkit for Mitsake research direction
  choices: first-principles reformulation, cross-domain transfer, mathematical
  modeling, bounded local algorithm search, and reconsideration of stalled
  directions. Load at major direction changes or bottlenecks, not for routine
  edits or every experiment.
license: MIT
metadata:
  version: "2.0"
  updated: "2026-12-27"
---

# Interdisciplinary algorithm discovery (Mitsake)

Use this to generate and evaluate **new directions**, not as a parallel research
protocol. Root policy and [`docs/research/METHODOLOGY.md`](../../../docs/research/METHODOLOGY.md)
govern claims and stage. Support commands are in
[`docs/research/SUPPORT_MANIFEST.md`](../../../docs/research/SUPPORT_MANIFEST.md).
Never edit engine defaults or promote from this skill.

## Divergence before anchoring

At a bottleneck or direction choice, state the problem from evidence in one or
two sentences. Before loading detailed historical conclusions, generate genuinely
different candidate mechanisms/observations: a first-principles reformulation, a
cross-domain transfer, a challenge to an inherited assumption, a way to eliminate
the bottleneck, and optionally a complementary combination or new architecture.
Work from neutral capabilities/constraints first, then retrieve history
selectively (`scientific_support.py card|reconsider`, `research_evidence.py
related|closed`, `discovery_tools.py transfer-search`). Treat old failures as
candidate/cohort-scoped evidence, not bans; record any material difference.

Label ideas, assumptions, predictions, and evidence distinctly. Preserve unusual
observations; postpone criticism until a short divergent pass is complete.

## Evaluation by stage

- **Exploration:** a concise observation/question plus a cheap informative probe
  is enough. `discovery_tools.py validate-proposal --stage exploration` is
  lightweight.
- **Mechanism development:** specify the mechanism hypothesis, assumptions,
  probe/ablation plan, cost/feasibility path, and evidence needed from the next
  step. Coupled changes and architecture prototypes are allowed.
- **Confirmation/promotion:** use the strict prospective contract
  (`validate-proposal --stage confirmation` if a formal proposal helps) and
  existing confirmation/adoption gates. External papers are motivation, not
  evidence for Mitsake.

For each candidate, ask: what is the mathematical/computational structure, what
is realistically recoverable, what is the cheapest discriminating test, and what
observation would falsify it? For expensive ideas, investigate an oracle/upper
bound or approximate version before discarding or optimizing prematurely.

## Deterministic tools

- `docs/research/discovery/tools/discovery_tools.py`: `triggers`, stage-aware
  `validate-proposal`, exact rational `bayes`, `ev` (EV/CVaR), `evsi`, and local
  `transfer-search`.
- Existing math environment: SymPy, NumPy, NetworkX, mpmath. Do not install new
  packages or call paid services without authorization.
- [`docs/research/discovery/PROTOCOL.md`](PROTOCOL.md) and
  `transfer_library.jsonl` hold the detailed protocol/transfer notes; load them
  only when relevant. `docs/research/support/` provides evidence cards and
  bounded retrieval.

## Cross-domain transfer and literature

Search the underlying concept, not only the word "Scrabble". For an imported
technique, identify the original assumptions, why it works there, the Scrabble
analog, invalidating differences, adaptation, expected value, failure modes, and
cheapest falsification. Check perfect-information, stationarity, i.i.d., exact-
oracle, and binary-outcome assumptions before transferring. Use `paper-lookup` /
`literature-review` for bounded primary-source searches; record identifiers and
distinguish source claims from reproduced evidence. Never fabricate citations or
novelty.

## Local algorithm search

If using program search/evolution, define the objective, cheap reproducible
evaluator, bounded candidate representation, correctness constraints, disjoint
validation split, and overfitting protection before running. The LLM proposes
structure; deterministic local code evaluates many candidates. No default/engine
integration without normal correctness and confirmation gates.

## Stagnation and portfolio judgment

`discovery_tools.py triggers` gives read-only signals; use them to pause and
reconsider, not to interrupt active work or reset sessions. Reallocate effort by
evidence, expected information value, cost, and engine maturity; there are no
fixed portfolio quotas. Prefer a materially different mechanism, architecture,
metric, or resource strategy over endlessly retuning a saturated family. Record
useful conclusions in existing roadmap/hypothesis/evidence artifacts, not new
parallel diaries.

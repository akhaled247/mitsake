# Interdisciplinary algorithm discovery protocol

Project protocol supporting
`.opencode/skills/interdisciplinary-algorithm-discovery/SKILL.md`. It
supplements `AGENTS.md`, `CONSTRAINTS.md`, `TASK.md`,
`docs/research/persistence/`, reliability rules, and route skills; it never
overrides them. Load the skill only at relevant boundaries.

## 1. Activation conditions

Use when one or more holds:
- starting a new major research direction or substantial architecture change;
- a fundamental algorithmic bottleneck persists after a diagnostic;
- `discovery_tools.py triggers` reports stagnation at a safe boundary;
- investigating an unfamiliar mathematical problem or representation;
- repeated rejection of related hypotheses/diminishing returns;
- evaluating a relevant external technique/paper for transfer;
- scheduled strategic synthesis/portfolio review.

Do not use for routine code edits, formatting, standard benchmark execution, or
each small experiment. Do not interrupt an in-flight job to run a creative
session. The main agent stays responsible for research; this layer helps propose
and test directions, not parallel engine development.

## 2. Divergent exploration (generate before evaluating)

At a safe boundary, read `docs/research/METHODOLOGY.md` and record the observed
bottleneck in one sentence. Generate candidate hypotheses **before** loading
detailed historical conclusions: provide neutral architectural facts/capabilities/
constraints first, then retrieve historical evidence selectively and record what
was seen before/after generation. When useful (not a rigid quota for every
note), generate at least four genuinely distinct candidates: first-principles
reformulation, cross-domain transfer, challenge to an inherited assumption, and
a way to eliminate the bottleneck; also consider complementary combinations and
materially different architectures/representations.

Label claims as idea/assumption/prediction/evidence. Preserve unusual ideas and
observations through generation; postpone criticism. Only after generation,
search external literature/transfer records and reopen one generation round if
assumptions changed. Do not confuse novelty with usefulness. Historical failures
are candidate/cohort/condition-scoped, not automatic mechanism exhaustion;
record material differences for reconsideration.

## 3. Convergent evaluation (stage-proportional)

Match validation depth to declared stage (`exploration`, `mechanism_development`,
`confirmation`, `promotion`):

- **Exploration:** a lightweight question/observation plus next useful probe is
  sufficient; `validate-proposal --stage exploration` checks minimum structure
  and treats the full math/transfer contract as optional.
- **Mechanism development:** require mechanism hypothesis, working assumptions,
  probe/ablation/interaction plan, observations and unresolved uncertainties;
  `--stage mechanism_development`. Deeper math/transfer contracts are required
  when relying on a mathematical or cross-domain claim.
- **Confirmation/promotion:** require the full structured first-principles
  contract and transfer contract (10 fields) if cross-domain: variables/units,
  assumptions, objective/utility, constraints, derivation steps, independently
  checkable prediction, cheapest falsification (change, metric/threshold,
  criterion, budget), competing alternatives, evidence needed. `validate-proposal`
  defaults to this strict confirmation contract.

For each candidate assess mathematical validity, computational feasibility and
recoverable value, dependencies, expected benefit vs baseline, cheapest
discriminating probe, and evidence required by stage. Reject superficial analogies;
an asymptotic result elsewhere is not Scrabble evidence. For expensive mechanisms
document cost and a plausible optimization/conditional-activation path before
abandoning. Keep why and what fresh evidence/material difference would reopen.

Validate structured proposals with:
```powershell
mitsake\.venv\Scripts\python.exe docs\research\discovery\tools\discovery_tools.py validate-proposal --file proposal.json --stage exploration
mitsake\.venv\Scripts\python.exe docs\research\discovery\tools\discovery_tools.py validate-proposal --file proposal.json --stage confirmation --require-transfer
```
Use deterministic math tools where relevant:
- `bayes`: exact rational posterior from prior + likelihood;
- `ev`: exact expected value and lower-tail CVaR;
- `evsi`: exact value of sample information for finite states/actions/signals;
- SymPy/NumPy/NetworkX for symbolic/numeric/graph checks (already installed).
Record tool command and output path in the experiment evidence when a
mathematical claim matters.

## 4. Cross-domain technique transfer (10 fields)

For every imported technique establish:
1. original problem; 2. underlying mathematical/computational structure;
3. why it works in its domain; 4. Scrabble analog; 5. important differences
that may invalidate the analogy; 6. proposed adaptation; 7. expected
computational/playing-strength benefits; 8. potential failure modes;
9. cheapest meaningful falsification; 10. evidence required for more
investment.

Search the underlying concept, not only "Scrabble". Examples: ranking and
selection/OCBA for candidate/trial allocation; common random numbers for paired
variance; value of sample information for deciding whether more simulation can
change an action; CVaR for risk diagnostics; belief-state POMDP for hidden
rack/bag inference; IS-MCTS/strategy-fusion caveats; proof-number search for
bag-empty endgames; evolutionary program search with local deterministic
evaluators. Full records live in `transfer_library.jsonl`; retrieve with:
```powershell
mitsake\.venv\Scripts\python.exe docs\research\discovery\tools\discovery_tools.py transfer-search --query "ranking selection"
```
Reject or mark transfer limitations where perfect information, deterministic
transitions, stationary opponents, i.i.d. sampling, cheap exact oracles, or
binary win/loss assumptions do not hold. An external paper's reported wins do
not transfer as evidence for Mitsake.

## 5. First-principles representation library

Consider explicitly: belief state `b(s)=P(hidden state | public history)`,
POMDP/sequential decision (state, action, transition, observation, utility),
expected utility/win probability, Bayesian posterior/conditional sampling,
value of information, risk-sensitive objective (CVaR/utility), optimal compute
budget allocation, variance reduction, approximation/bounds/dominance,
combinatorial enumeration, and statistical learning/calibration. State which
objective the engine actually optimizes vs proxies. For consequential claims
follow `deepseek-research-reliability`; routine engineering changes do not need
lengthy derivations.

## 6. Stagnation triggers and strategic reconsideration

Run at cycle boundaries:
```powershell
mitsake\.venv\Scripts\python.exe docs\research\discovery\tools\discovery_tools.py triggers
```
Signals are read-only and evidence-based. Current detector flags:
`no_accepted_in_window`, `consecutive_no_advance`,
`repeated_screen_confirmation_failure`, `repeated_closed_directions`,
`direction_concentration`, `diagnostic_or_invalid_drift`. Thresholds can be
adjusted on the CLI for sensitivity checks; do not tune them after seeing a
result to force a trigger.

On a trigger at the next safe boundary: run one bounded divergent/convergent
pass (Section 2–4), inspect relevant verified literature, and choose at most one
cheap probe or explicitly record why no new probe is selected. Triggers never
restart the session, alter the goal/model, cancel jobs, or require immediate
interruption. Do not merely repeat an unchanged failed configuration on the same
cohort; distinguish candidate/cohort closure from mechanism exhaustion and
record any material difference (representation/objective/evaluator/activation/
foundation fix/complement/distribution/compute) before a new exploration or
development route, with fresh independent evidence required for confirmation.

## 7. Portfolio management

There are no fixed portfolio percentages or required family allocations. Choose
the mix of incremental engineering, new algorithms, literature/transfer, and
synthesis that best serves expected competitive improvement given observed
productivity, computational cost, uncertainty, and engine maturity. Prefer
diversifying when a direction saturates or proxies fail confirmation. Record
optional rationale in existing roadmap/state overlays; do not create a parallel
planning ledger or assign yourself busywork to satisfy a quota.

## 8. Automated algorithm discovery

Preconditions before local search/evolution:
- objective function and metric explicitly defined (strength or clearly labeled
  proxy);
- cheap, deterministic, reproducible evaluator on frozen inputs;
- candidate representation with bounded grammar/parameters and correctness
  constraints;
- independent validation split (disjoint roots/clusters; avoid leakage);
- archive/selection/mutation mechanism, reproducibility record;
- protection against evaluator overfitting;
- no default/engine entry without existing correctness + research gates.

Workflow: LLM proposes representation/structure; deterministic local program
mutates/scores/selects in bulk (no LLM call per candidate); validate on heldout
split; inspect failure cases/trace; only then consider registered experiment.
Extract general principles from FunSearch/AlphaEvolve/ShinkaEvolve/OpenEvolve;
do not install heavy frameworks or use external paid APIs (see
`EXTERNAL_RESOURCES.md`).

## 9. Literature discovery

Use existing `paper-lookup`/`literature-review` or OpenAlex/Crossref/arXiv/
Semantic Scholar APIs. Prefer primary papers/official docs/maintained repos.
Search concepts as above, bound queries, record date/query/source IDs/access
status, distinguish abstract/source-reported claims from demonstrated
reproduction, dedupe existing `LITERATURE.md`/vault records, and avoid repeated
retrieval of the same sources. Never fabricate citations, results, or novelty.
Useful prospective source registry: `EXTERNAL_RESOURCES.md` and verified IDs in
`transfer_library.jsonl`.

## 10. Durable knowledge transfer and selective retrieval

Canonical knowledge stays in `LITERATURE.md`, vault `papers/`,
`references/`, `RESEARCH_INDEX.md`, `CROSS_GAME_INSIGHTS.md`,
`STRENGTH_CROSS_DISCIPLINE_NOTES.md`, `NEGATIVE_RESULTS.md`, and closed
experiment artifacts. The new local layer adds only:
- `transfer_library.jsonl`: append-only compact entries (10 transfer fields +
  source, status, evaluated_in, failure modes, cheapest falsification);
- `TRANSFER_LIBRARY.md`: human index;
- `discovery_tools.py transfer-search`: selective keyword retrieval.
Update statuses by appending a revised row or registering evaluation IDs; do not
rewrite past failures or inject the whole library into context.

## 11. Independent perspectives and model diversity

For difficult mathematical derivations or stalled architecture questions, when
expected benefit exceeds inference cost, optionally use a fresh-context
reviewer. Give it the problem/evidence without showing the original proposal to
reduce anchoring; ask for alternative formulations, counterexamples, or
critique. Use the same authorized model, no paid fallback or new subscription,
bounded output; integrate only verifiable claims. Not for routine work; do not
change main model or spawn concurrent competing research sessions. Existing
`deepseek-research-reliability` fresh-context review remains the pattern for
verification.

## 12. Boundaries

Never weaken tests/gates, reuse/retire seeds improperly, promote defaults without
registered adoption criteria, copy restricted third-party code/data, send
NWL23/restricted data externally, install dependencies/plugins/OS tasks without
authorization, or enable paid inference. Keep main session context stable:
selective skill loading and bounded retrieval only.

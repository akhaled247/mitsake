---
name: expert-cognition-and-humanities-reasoning
description: >-
  Selective humanities- and expertise-informed reasoning lens for consequential
  conceptual bottlenecks, unexplained expert/engine behavior, conflicting
  representations, surprising findings, and inherited assumptions. Separates
  empirical findings, theory, interpretation, anecdote, and speculative transfer;
  supports representation switching, strategic affordance/situation analysis,
  case precedents, argument reconstruction, ACH, defamiliarization, conceptual
  blending, and calibrated uncertainty. Never for routine edits/experiments, and
  never claims human-like mental states for the engine or treats expert decisions
  as correctness oracles. Supplements discovery, critical-thinking, reliability,
  and route gates without replacing them.
license: MIT
metadata:
  version: "1.0"
  installed: "2026-12-26"
---

# Expert cognition and humanities reasoning (Mitsake)

Use this skill only for conceptual work where the existing scientific,
mathematical, and discovery skills have left an interpretive or representational
gap. It is a lens for generating questions and richer representations, not a
source of truth or a replacement for experiments, move generation, exact
endgames, reliability, or champion gates.

Full evidence and applications:
- `docs/research/humanities/EXPERTISE_AND_HUMANITIES_REVIEW.md`
- `docs/research/humanities/APPLICATIONS.md`
- References here: `evidence-map.md`, `researcher-moves.md`,
  `engine-strategic-lens.md`.

## 1. Epistemic rules (mandatory)

Label every substantive claim as one of: **established empirical finding**,
**replicated/consistent empirical evidence**, **theoretical model**,
**interpretive framework**, **anecdotal report/statement**, **speculative
analogy**, or **proposed computational adaptation**. Do not blur them.

- Do not anthropomorphize the engine or claim a language model has human
  cognitive/psychological mechanisms because behavior looks similar.
- Do not infer private thoughts, intentions, mental states, or neurological/
  medical traits of individual players (including Nigel Richards) from moves.
  Infer only from observable records; distinguish player-stated rationale,
  analyst interpretation, and independently verified outcome.
- Expert behavior is a **hypothesis source**, not an optimality oracle. A single
  impressive play is an existence example, not a base rate or proof of a strategy.
- Do not fabricate introspective explanations, quotes, citations, or unavailable
  timing/eye-tracking data. State what data is unavailable.
- Prefer functional transfer: define the observable/computational property, why
  it could matter, invalidating differences, and the cheapest falsification.
  Reject metaphors with no operational consequence.
- Preserve legal move completeness, exact endgame correctness, public-information
  constraints, seed/gate rules, and all existing route authority.

## 2. When to activate (selective; not routine)

Activate only when at least one holds:
- a consequential conceptual bottleneck or representation conflict;
- an unexplained expert decision, engine behavior, or surprising experimental
  result/contradiction;
- a strategically unfamiliar position/pattern requiring a new abstraction;
- an inherited assumption may be constraining discovery (e.g. all candidates
  reduced to trial count/depth/static equity);
- a strategic synthesis or stalled direction where existing representations
  produce diminishing returns;
- evaluating whether an expert/humanities concept could transfer to the engine.

Do **not** activate for routine code edits, ordinary experiments, formatting,
standard benchmark checks, or every literature read. Do not interrupt an active
job; work at a safe boundary. Do not load all references unless needed.

## 3. Researcher-oriented conceptual moves

Use one or two, time-boxed, when stuck or interpreting ambiguity:

1. **Defamiliarization:** describe the problem without conventional terms
   ("a move is a commitment altering future accessibility"; "a rack is a set of
   conditional future actions"; "a board is a landscape of reachable premiums").
   Keep only descriptions that translate to variables/features/tests.
2. **Conceptual blend:** state input frames, shared structure, emergent
   structure, what becomes expressible, and the computational interpretation.
   Reject blends that only produce appealing language.
3. **Close reading:** examine qualifications, hedging, units, seed blocks,
   contrasts, and missing comparisons in a consequential artifact. Use sparingly
   on high-stakes records, not every document.
4. **Argument reconstruction:** explicit claim, premises, implicit premises,
   evidence, alternatives, assumptions, scope, qualifier, rebuttal conditions.
5. **Abduction / competing hypotheses:** generate ≥2 mechanism-distinct
   explanations for a surprising observation; map evidence consistency in ACH;
   identify evidence that discriminates (especially disconfirming evidence), then
   turn promising explanations into independently testable claims.
6. **Case-based precedent:** identify material facts, decision, outcome/source
   quality, similarities, material differences, breakdown conditions, and a
   transfer hypothesis test. Prefer structural over visual similarity.
7. **Epistemic humility / calibrated uncertainty:** preserve competing plausible
   interpretations when evidence is underdetermined; assign a provisional
   confidence and state what observation would change it. Still choose an action
   when a decision is required; do not stall in endless interpretation.
8. **Targeted bias check (only with observable evidence):** before a major
   preregistration, ask whether a planned test repeats a closed direction
   (anchoring/functional-fixedness analog), ignores disconfirming results
   (confirmation analog), or escalates a failing route; do not assume the same
   mechanisms as human biases and do not add generic checklists.

## 4. Engine-oriented strategic lens

Use only to propose testable representations/hypotheses for the main agent; the
harness does not edit the engine. Keep hidden information out.

- **Situation awareness levels:** separate (a) public observables, (b) inferred
  state (belief over unseen tiles/opponent rack/policy), (c) projected
  opportunities/threats, (d) strategically consequential future developments,
  (e) uncertainties that could change the decision.
- **Strategic affordances:** distinguish executable legal actions, latent
  one-tile/extendable opportunities, conditional opportunities (depend on draw/
  opponent), player-specific access, uncertainty-dependent value, and
  opportunities destroyed by a move. Do not treat affordance names as features
  until formally defined from public state.
- **Recognition-primed intentions:** propose candidate intentions (preserve
  structure, create future opportunity, restrict opponent region, maintain
  flexibility, resolve threat, change phase) to **order/explain** candidates,
  never to replace comprehensive move generation. Trigger broader analysis when
  recognition confidence is low/unfamiliarity high.
- **Representation conflict / switching:** when two public-information
  representations disagree (e.g. static equity vs sampled rollout vs defensive/
  threat exposure vs seed variance), flag the position for deeper analysis; test
  whether disagreement predicts decision instability or reference regret.
- **Trajectories and precedents:** compact milestone/commitment/reversibility
  representations and structurally similar historical positions are hypotheses;
  ground them in legal dynamics and uncertainty, not fictional narratives.
- **Linguistic structure:** complete lexicon/movegen removes human vocabulary
  retrieval limitations; investigate only functional combinatorial structure
  (hooks, extensions, cross-word availability, tile/rack connectivity), never
  semantic meaning as move-quality evidence.
- **Pragmatics/opponent moves:** a move is both state change and evidence; keep
  hard public constraints separate from policy-dependent likelihoods; do not
  assume intentional signaling or mind-reading.

## 5. Workflow and deterministic helpers

At a safe boundary:
1. Retrieve relevant evidence: `research_evidence.py related M#`,
   `closed "topic"`, `search "query"`; position precedents via
   `position_lab.py list/show`.
2. Choose one lens from §§3-4; write a compact note using the templates in the
   references; label evidence status and competing explanations.
3. Validate structure with deterministic helpers (no inference calls):
   - `docs/research/tools/humanities_reasoning.py check-case --file case.json`
   - `... check-argument --file argument.json`
   - `... ach --file hypotheses.json`
4. Convert any promising insight into a precise, bounded, independently
   assessable hypothesis/test. Note falsification criterion, budget, hidden-info
   safety, and whether existing evidence already closes the route.
5. Update existing research memory/backlog only if actionable; do not create a
   parallel ledger. Return to the normal research/reliability gates.

If a claim could change engine behavior or a research conclusion, follow
`deepseek-research-reliability` and the relevant protocol/route skills. If a
mathematical transfer is proposed, use `interdisciplinary-algorithm-discovery`
and its validator/math tools. Do not duplicate those workflows here.

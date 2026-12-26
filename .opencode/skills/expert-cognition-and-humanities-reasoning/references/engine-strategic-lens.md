# Engine strategic lens (hypotheses only; no engine edits by harness)

This file translates expertise/humanities concepts into **testable public-state
representations**, not engine claims. Any computational feature must be defined
from legal public state, checked for hidden-information leakage, and validated
against independent positions/outcomes under existing route gates.

## 1. Situation-awareness layers
Separate explicitly:
1. **Observable public state:** board, own rack, scores, turn/history, remaining
   tile multiset multiplicity, bag count, game phase.
2. **Inferred/uncertain state:** belief over opponent rack/bag/order and
   opponent policy (marginalized; never read hidden truth).
3. **Comprehension/relationships:** which tiles/hooks/premiums are accessible
   to whom; threats/opportunities implied by current state.
4. **Projection:** short-horizon plausible next states/opponent replies,
   opportunities created/lost, scoring/phase transitions.
5. **Consequential uncertainty:** which unknown could change the preferred
   action (value of information), and which uncertainty is irrelevant.

Test question: does a representation of layers 3–5 add decision/error prediction
beyond static equity and existing search features on fresh public positions?
Do not implement a narrative parser or simulated introspection.

## 2. Strategic affordances (functional typology)
Potential formalizable objects derived from public state:
- **Executable now:** legal actions (generator remains complete).
- **Latent one-step:** hook/extension opportunities from current board/rack/
  remaining multiset (e.g., legal next-turn words using a board anchor).
- **Conditional:** opportunity available only given a specific draw/opponent
  reply (probability/uncertainty must come from legal public distribution).
- **Asymmetric:** opportunity available to the opponent given public board/
  unseen distribution but not to us (or vice versa).
- **Uncertainty-dependent:** action value sensitive to hidden rack/bag belief.
- **Evanescent:** opportunities destroyed by choosing a particular move.

Candidate features: counts/values of one-tile extension hooks, premium-square
accessibility by remaining tile classes, bingo-compatible rack/tile coverage,
opponent high-reply threat exposure, move-induced opportunity loss. Keep raw
lexicon legality exact; no bag-order/rack leakage. Require ablation against
simple static features and heldout positions.

## 3. Recognition-primed intentions as candidate ordering/explanation
Define a small set of public-state intentions (not prescribed from above):
- preserve/reshape board structure (block/open regions);
- create future scoring access (hook/premium);
- restrict opponent accessibility/deny region;
- maintain flexibility under tile uncertainty;
- resolve an immediate threat/dependency;
- change phase (e.g. accelerate bag depletion, enter exact endgame).

Use for candidate ordering/explanation **after** comprehensive generation; never
replace legal move generation or exact endgame. Any ordering rule must pass
similarity-to-reference and downstream paired tests. Low recognition confidence
or unfamiliar position should trigger broader search, not premature narrowing.

## 4. Representation conflict as an uncertainty signal
Maintain multiple public representations cheaply, e.g.:
- static equity/leave;
- sampled rollout mean/variance across legal hidden worlds;
- defensive/opponent-accessibility exposure;
- multi-seed action stability (observed in audit logs);
- exact/bounds feasibility near endgame boundary.

Hypothesis: positions where representations disagree have higher reference
regret / action instability, so compute allocation could adapt (not merely add
uniform trials). Falsification: on frozen public roots, measure whether
disagreement predicts heldout oracle regret/action flip better than baseline
variance features; then test whether reallocating effort improves outcomes at
equal wall-clock. Existing M1464/M1466/M1468 and racing evidence must be checked
first via `research_evidence.py`.

## 5. Strategic trajectories / turning points
Summarize futures as compact event skeletons (not fictional narratives):
- key events: bingo/high-turn, premium closure, bag empty, rack depletion,
  score lead crossing, forced endgame;
- commitments/reversibility: which actions reduce future options; delayed
  consequences; dependencies between events;
- competing plausible futures with probabilities from legal dynamics.
Test whether milestone features explain loss/profile patterns better than raw
cumulative scores, or identify decision points with higher regret; never replace
search with generated stories.

## 6. Lexical/orthographic structure (functional only)
Complete lexicon + efficient movegen already remove human vocabulary retrieval.
Candidate transfer only for **future availability/combinatorial structure**:
- hook/extension graph connectivity around board anchors;
- rack compatibility with remaining unseen tile counts;
- cross-word/parallel premium interactions and word-length distributions.
Semantics/meaning is not a legal scoring feature; do not add semantic models.
Linguistic-neighborhood findings are about human lexical retrieval and do not
establish move-quality value.

## 7. Pragmatics / opponent actions as evidence
Observable action is both board change and data:
- hard constraints (tiles played, board legality, clock if recorded);
- model-dependent likelihood (what opponent policy might choose, given hidden
  state); estimate/calibrate from public logs; keep competing models;
- never assume intentional signaling; treat ambiguous moves as ambiguous
  evidence; low-confidence opponent model should not override strong search.
Existing opponent modeling literature (Richards & Amir 2007; repo R-15) already
addresses Bayesian rack inference; do not duplicate without new testable angle.

## 8. Metacognitive calibration indicators (engine)
Use measurable indicators only: sample variance across hidden worlds/seeds,
cross-representation disagreement, exact-solver boundary/coverage limits, OOD
features relative to historical public positions, calibration curves/Brier for
predicted outcomes/win probabilities. Verbal confidence is not calibration.
Any adaptive compute policy needs equal-work and clock accounting.

## 9. Promotion requirements for any engine hypothesis
Label as **proposed computational adaptation**; specify public inputs, invariants
(legal moves/exact endgame/hidden-info), baseline, equal-work comparison,
independent validation split, cheapest falsification, and route preregistration.
No engine change or default claim follows from a metaphor, expert anecdote, or
case precedent alone.

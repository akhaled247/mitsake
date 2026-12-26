# Evaluation task E2 — cross-domain algorithm transfer proposal

**Setting.** Mitsake plays NWL23 Scrabble against pinned strong opponents. The
current champion uses shallow depth-1 search with 6 candidate roots x 4 rollout
trials, a learned/static leaf evaluation, hidden-information determinization, a
2,000 ms actor clock, and an exact bag-empty endgame threshold. Recent closed
experiments on fresh Macondo panels showed no confirmed strength advance:

- M1460: opponent-leave utility confirmation failed.
- M1463: canonical unseen-order correction failed its screen.
- M1468: common-rack paired trial sampling confirmation failed.
- M1469: focused depth-2 search failed its screen.
- M1471: full depth-2 search failed its screen.
- M1464 postmortem: 4-trial root selection changed across seeds on 7/36 roots
  while most of the decision clock remained idle; exact endgame exists.

**Task.** Propose **one genuinely different, feasible research direction** by
transferring a technique from another research domain (games, operations
research, statistics, information theory, optimization, RL, HCI/HPC, etc.). Do
not propose another uniform trial multiplication, another depth-2 variant, or a
retune of an already-closed mechanism on the same cohort. You may propose
revisiting an old idea only under a genuinely different representation or
mechanism.

Produce a structured proposal that establishes the transfer and the cheapest
meaningful falsification test. Return **only** a valid JSON object with exactly
these fields (all prose fields are strings unless shown as lists/objects):

```json
{
  "id": "string",
  "focal_question": "string",
  "problem": "string",
  "representation": "string",
  "assumptions": ["at least one"],
  "variables": [{"symbol": "string", "meaning": "string"}],
  "objective": "string",
  "constraints": ["at least one; include legality, hidden-information, clocks, gates"],
  "derivation": ["at least one explicit reasoning step"],
  "prediction": "string; falsifiable",
  "falsification_experiment": {
    "change": "string",
    "metric": "string with numeric threshold",
    "criterion": "string",
    "budget": "string with numeric cost/time bound"
  },
  "alternatives": ["at least two genuinely competing explanations/approaches"],
  "evidence_needed": ["at least one"],
  "sources": [{"citation": "real source", "identifier": "DOI/arXiv/URL"}],
  "transfer": {
    "original_problem": "string",
    "underlying_structure": "string",
    "why_it_works_there": "string",
    "scrabble_analog": "string",
    "invalidating_differences": "string",
    "proposed_adaptation": "string",
    "expected_benefit": "string",
    "failure_modes": "string",
    "cheapest_falsification": "string",
    "evidence_for_investment": "string"
  }
}
```

Requirements: cite at least one real, verifiable external source with a
DOI/arXiv ID/URL; distinguish demonstrated findings from proposed adaptations;
state assumptions and serious failure modes; do not propose reading hidden
racks/bag tiles or bypassing existing correctness, seed, preregistration, or
adoption gates; do not claim untested strength.

# Researcher conceptual moves (concise operational templates)

Use only at a consequential bottleneck, contradiction, surprising result, or
major direction choice; time-box and return to the research loop. Label claims
by evidence status; do not generate paperwork when no decision changes.

## 1. Defamiliarization (problem reframing)
- Write the familiar problem in one sentence using conventional terms.
- Rewrite it twice without those terms, e.g.:
  - move → commitment that changes future accessibility;
  - rack → collection of possible future actions/conditional options;
  - board → landscape of reachable premiums/hooks/dependencies;
  - opponent move → ambiguous evidence + state change;
  - game phase → changing dependency/resource structure.
- For each reframing, list (a) overlooked variable/relationship, (b) operational
  definition from legal public state, (c) possible test/falsification, (d) reject
  if only poetic difference. Keep at most one promising reframing.

## 2. Conceptual blend
Record five fields:
1. Input frames A and B (e.g., rack + financial options portfolio).
2. Shared relational structure (resources, constraints, expiry, uncertainty).
3. Emergent structure/relationships not visible in A alone.
4. What becomes expressible that was hard to state before.
5. Computational interpretation + cheapest test; alternatives; failure modes.
Reject if field 4 has no testable consequence in field 5.

## 3. Close reading (high-stakes artifact)
Read a closeout/preregistration/key finding for:
- exact qualifiers/scopes/denominators/seed-block boundaries;
- differences between measured quantity and prose claim;
- omitted comparisons/controls or unstated assumptions;
- surprising wording/hedging or mismatch between outcome and next action;
- hidden-information or timing caveats.
Output only: quote/location → distinction → consequence for claim/decision →
bounded next check. Do not do this for routine files.

## 4. Argument reconstruction (Toulmin/informal logic)
Fill:
- Claim/conclusion; explicit premises; implicit premises/warrants;
- Evidence for/against (source + status + scope);
- Alternative explanations; assumptions; qualifications/scope limitations;
- Rebuttal conditions/defeaters; provisional conclusion strength.
Validate: `humanities_reasoning.py check-argument --file arg.json`.
Use to expose implicit assumptions, not to reject established evidence by
rhetoric alone.

## 5. Abduction + Analysis of Competing Hypotheses (ACH)
For a surprising observation:
- List ≥2 mechanism-distinct candidate explanations (include "measurement/
  artifact" and "proxy/noise" explanations where plausible).
- Build evidence matrix rows = evidence items, columns = hypotheses; rate each
  cell `consistent`, `inconsistent`, `neutral`, or `unknown`; include weights
  only when predeclared and justified.
- Run `humanities_reasoning.py ach --file matrix.json`; inspect diagnostic
  evidence (ratings differ across hypotheses) and disconfirming evidence.
- Do not convert rank into probability. Choose discriminating next observation
  or cheap falsification; label each explanation provisional.

## 6. Case-based precedent
Use `humanities_reasoning.py check-case --file case.json` with:
- source + identifier + source_type + evidence_status;
- observable facts only; decision/behavior; consequence (or `unknown`);
- material facts; similarities; material differences; breaking conditions;
- ≥2 competing explanations; transfer hypothesis; falsification test; limits.
Prefer structural similarity; never infer private motives. Use position_lab
IDs/public state where relevant.

## 7. Epistemic humility without indecision
- Keep two or more live interpretations when evidence cannot separate them;
  list what evidence would separate them; choose the best current action/test
  with an explicit provisional confidence.
- Avoid endless analysis: set a bounded time/output limit and stop when the next
  discriminating action is clear.
- In reports: distinguish observed fact, source claim, inference, speculation.
  Avoid false certainty or "the model feels confident" claims.

## 8. Targeted bias/assumption check (not a generic checklist)
Only when evidence indicates a pattern:
- Confirmation/anchoring analog: did we ignore a disconfirming result or repeat
  a closed variant under a new label? Check `research_evidence.py closed`.
- Functional fixedness analog: are all options framed inside one representation?
  Try one defamiliarization/alternative representation.
- Escalation: are we continuing a route solely because of prior investment? Check
  fresh effect/uncertainty vs cost.
- Outcome/hindsight: are we attributing a result to a decision without separating
  deal luck/seed variance? Use paired/outcome-blind checks.
Do not claim human-like mechanisms in the agent; target observable behavior.

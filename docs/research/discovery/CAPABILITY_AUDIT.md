# Capability audit — reasoning, creativity, and algorithm discovery

Date: 2026-12-26. Scope: project-local skills under `.opencode/skills/` and
`.agents/skills/`, main-agent guidance, deterministic scripts in the repository,
available Python packages, and the research history in
`docs/research/EXPERIMENTS.jsonl`, `SESSION_CHECKPOINT.md`, vault closeouts, and
`RESEARCH_LOG.md`. No engine source, seeds, active experiment, or main-session
context was modified by this audit.

## 1. Installed skill inventory (before this task)

Counts: **43 pre-existing skills** = 18 under `.opencode/skills/` + 25 under
`.agents/skills/`. Provenance/audit history is in `docs/research/SKILLS_MANIFEST.md`
(previous side-session audit found the context-engineering, scientific, and
engineering skills safe/local-only where applicable).

| Capability | Existing support | Type of support | Gap / assessment |
| --- | --- | --- | --- |
| Scientific creativity | `scientific-brainstorming` (independent generation, clustering, adversarial review, criteria), references and deterministic scaffold/eval scripts | Guidance + optional local scripts; no observed empirical validation in this repo | Strong method guidance, but not integrated with experiment history or event triggers; scripts not routinely used by main loop |
| Hypothesis generation | `.agents/skills/hypothesis-generation` (rivals, prediction matrices, schema/lint scripts), `scientific-brainstorming` | Guidance + deterministic validation templates | Overlaps brainstorming; no stagnation/portfolio trigger; no explicit cross-domain transfer contract |
| Mathematical reasoning | `deepseek-research-reliability` math checklist; SymPy 1.14.0, NumPy 2.5.5, NetworkX 3.7, mpmath 1.3.0 installed; `statistical-analysis` and `statistical-power` scripts | Guidance + installed libraries + some scripts | No exact Bayesian/EVSI/CVaR/local decision CLI; no solver/SMT/SciPy; mathematical claims mostly manual review; reliability skill covers verification not formulation |
| First-principles analysis | `scrabble-autonomous-research` says to challenge proxies/architecture; `scientific-critical-thinking` | Mostly guidance | No required variable/assumption/objective/constraint/derivation/prediction contract; representation catalog not collected in one place |
| Interdisciplinary knowledge transfer | `scrabble-search-and-opponent-modeling`; vault `CROSS_GAME_INSIGHTS.md` (informal table, historical); `STRENGTH_CROSS_DISCIPLINE_NOTES.md` (working notes with informal citations) | Guidance + static prose notes | No reusable 10-field protocol, no searchable transfer registry, no linkage to evaluated-in experiment IDs/status; citations informal and aging |
| Literature discovery | `.agents/skills/paper-lookup` (18 scholarly APIs + parser scripts), `literature-review` (workflow/scripts), `docs/research/LITERATURE.md` + vault index | Guidance + executable network scripts (requires network; some optional paid/PDF features) | Capable but not integrated routinely; `LITERATURE.md` is only template; no local dedupe/query log/transfer linkage; literature notices can be lost |
| Algorithm design | `research-to-implementation`, `search-diagnostics`, `rust-performance`, domain search skill | Guidance + route scripts | Good implementation/verification guidance, but no systematic generation/evaluation of new algorithm representations |
| Architecture exploration | `scrabble-autonomous-research` mentions architectural alternatives; checkpoint/log history records many variants | Guidance only | No explicit divergent mechanism or assumption-challenge trigger; recent experiments concentrated inside existing shallow-search family |
| Analogical reasoning | General brainstorming/critical-thinking guidance | Guidance only | No analogy validity checklist, no invalidating-difference requirement, no examples of shallow analogy rejection |
| Automated algorithm discovery | None found | Absent | No deterministic local search/evolutionary/program-discovery evaluator harness; no benchmark/evaluator hygiene protocol for generated candidates |
| Strategic research planning | `scrabble-autonomous-research` strategic synthesis; roadmap overlay; `scientific-brainstorming` | Guidance (mostly manual) | No portfolio-allocation guideline, no event-triggered stagnation detector, no deterministic linkage from negative history to reconsideration |
| Overlooked assumptions | `deepseek-research-reliability` (fresh-context/adversarial review), `scientific-critical-thinking`, `hypothesis-generation` rival matrix | Guidance + reliability scripts | Reliability drives correctness review; no discovery-specific independent-generation protocol or assumption register/event trigger |
| Unconventional solutions | Only general brainstorming guidance | Guidance only | Divergent exploration not separated/enforced; no instruction to eliminate a bottleneck rather than optimize it; no bounded creative-session template |

### Redundancy and overlap findings

- `scientific-brainstorming` and `.agents/skills/hypothesis-generation` overlap
  substantially (independent generation, rivals, evidence boundaries). Keep both
  but activate selectively: brainstorming for divergent options, hypothesis
  generation for a structured testable record.
- `scientific-critical-thinking` overlaps `peer-review`; use critical-thinking
  for claim/evidence appraisal, `peer-review` only for protocol/manuscript-style
  structured review.
- `paper-lookup` and `literature-review` overlap on searching; `paper-lookup` is
  better for bounded identifier/topic retrieval with 18 APIs, `literature-review`
  for synthesis/PRISMA workflow. Do not install another literature skill.
- `scrabble-autonomous-research` overlaps `.agents/skills/scrabble-autoresearch`
  (bounded loop), route skills, and context-engineering skills. The unified
  protocol intentionally wraps them; avoid adding another loop controller.
- `continuous-context-management`, context-* skills, filesystem-context, and
  memory-systems overlap on prompt/memory discipline; selective activation is
  already documented and should be preserved.

**Conclusion:** more skills would mostly duplicate instructions. The real gaps
are executable support and event integration for transfer, quantitative
reasoning, stagnation detection, and discovery evaluation.

## 2. Historical stagnation signals (observed, not assumed)

Deterministic scan (`discovery_tools.py triggers`, saved output:
`docs/research/discovery/stagnation_scan_2026-12-26.json`) of the 15 parseable
records in `docs/research/EXPERIMENTS.jsonl` (plus one malformed concatenated
record issue, preserved):

- Outcome classes: **10 no_advance, 2 pending_validation, 2 diagnostic,
  1 invalid_or_aborted, 0 accepted**.
- Fired signals:
  1. `no_accepted_in_window` (high): 0 accepted in last 10 evaluated records
     (M1416..M1471).
  2. `consecutive_no_advance` (high): 5 consecutive no-advance outcomes
     (M1460, M1463, M1468, M1469, M1471).
  3. `repeated_screen_confirmation_failure` (high): M1417→M1418
     (candidate width), M1451→M1460 (opponent-leave utility). Vault closeouts
     additionally show M1466→M1468 (paired trial sampling), absent from the
     JSONL register — a data-completeness gap worth fixing at the next safe
     append boundary.
  4. `repeated_closed_directions` (medium): candidate_width (M1418, M1419) and
     depth2_search (M1469, M1471); opponent-leave, canonical-order, paired
     sampling also closed on their cohorts.
  5. `diagnostic_or_invalid_drift` (low): M1461/M1464 diagnostics within the
     recent slice without a resulting accepted improvement.
- Broader vault check: 33 closeout files M1400–M1471 surveyed; recent verdicts
  are dominated by no-advance, feasibility/activation, or diagnostics
  (e.g. M1404–M1414 endgame/order variants rejected; M1443 spatial rejected;
  M1460/M1463/M1468/M1469/M1471 screens/confirmations failed). `RESEARCH_LOG.md`
  has 252 unique M-ids and ~89 `CLOSED` mentions; closeout/results files are
  ~1,026, with ~78 `NO ADVANCE` and ~81 `NO STRENGTH INFERENCE` mentions.
- Repeated patterns: uniform trial/depth multiplication (M1465/M1469/M1471),
  utility/width/floor tuning (M1414–M1419, M1451/M1460), paired sampling
  (M1466/M1468), canonical ordering (M1463); proxy screens pass then fail
  confirmation; diagnostics identify real issues (M1464) but follow-up variants
  do not transfer to playing strength. This is evidence of **architectural
  anchoring and linear variant exploration**, not proof that no progress is
  possible — gates correctly rejected unsupported candidates.

## 3. Genuine gaps addressed by this capability layer

1. Cross-domain transfer protocol + searchable registry linking verified sources
   to Scrabble analog, invalidating differences, tested experiment IDs/status.
2. Structured first-principles proposal contract + deterministic validator.
3. Local deterministic decision-math tools (exact Bayes, EV, lower-tail CVaR,
   EVSI, transfer search) using stdlib; existing SymPy/NumPy/NetworkX documented.
4. Event-triggered stagnation scanner and non-interrupting recommendation;
   portfolio heuristic documented (not mandatory quotas).
5. Local-first automated algorithm discovery protocol (objective, evaluator
   representation, correctness, independent validation, overfitting protection).
6. Bounded literature discovery workflow and provenance integration without new
   dependencies or duplicate skills.
7. Bounded independent-perspective protocol for difficult mathematical/design
   choices, reusing fresh-context principles without changing the main model.
8. Lightweight empirical evaluation of the enhanced harness vs baseline (known-
   answer math plus blinded cross-domain proposal scoring), with overhead reported.

## 4. Not adopted / remaining limitations

- No external skill or executable package installed; SciPy/Z3/OR-Tools/
  Hypothesis/PyMC/JAX remain absent and require authorization if later justified.
- No full automated evolutionary loop installed; FunSearch/AlphaEvolve/
  ShinkaEvolve/OpenEvolve are references for methodology, not dependencies.
- Main agent's model, prompt, active goal, and session were not changed; the new
  skill is selectively discoverable and a concise directive is queued through the
  existing non-interrupting inbox mechanism.
- Assistant capability gains cannot be established from instructions alone; see
  `evaluation/EVALUATION_REPORT.md` for the bounded empirical result and limits.

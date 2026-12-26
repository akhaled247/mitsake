# Humanities and expert-cognition capability layer

This directory contains the evidence review, concrete applications, and examples
for the selective skill
`.opencode/skills/expert-cognition-and-humanities-reasoning/SKILL.md`.

## Files

| Path | Purpose |
| --- | --- |
| `EXPERTISE_AND_HUMANITIES_REVIEW.md` | Evidence-grounded review: expert Scrabble observations, cognitive/expertise mechanisms, humanities/social-science methods, evidence-status labels, prioritized functional transfer opportunities, limitations, verified references |
| `APPLICATIONS.md` | Concrete repo-based applications: ACH on M1466/M1468, argument reconstruction M1464→M1465, PERNOCTATED precedent audit, defamiliarization/conceptual blend, close reading, position curriculum, preliminary usefulness/limits |
| `examples/ach_m1466_m1468.json` | ACH matrix over five competing explanations for paired-sampling discrepancy |
| `examples/argument_m1464_m1465.json` | Explicit premises/implicit premises/evidence/scope for the uniform-trial inference |
| `examples/case_pernoctated.json` | Structured case analysis with source, observable facts, differences, rival explanations, falsification |
| `docs/research/tools/humanities_reasoning.py` | Deterministic `check-case`, `check-argument`, `ach` CLI (stdlib; no inference) |
| `docs/research/tools/tests/test_humanities_reasoning.py` | 5 unit tests for ACH ranking/diagnostics/validation and case/argument schemas |

## Commands

```powershell
$py = 'C:\GitHub\scrabble\mitsake\.venv\Scripts\python.exe'
& $py docs\research\tools\humanities_reasoning.py ach --file docs\research\humanities\examples\ach_m1466_m1468.json
& $py docs\research\tools\humanities_reasoning.py check-argument --file docs\research\humanities\examples\argument_m1464_m1465.json
& $py docs\research\tools\humanities_reasoning.py check-case --file docs\research\humanities\examples\case_pernoctated.json
```

## Activation and boundaries

- Skill is **selective**: consequential conceptual bottlenecks, unexplained
  expert/engine behavior, representation conflicts, surprising findings,
  inherited assumptions, or strategic synthesis boundaries only; never routine
  code edits/experiments or interrupting active jobs.
- No engine source, defaults, seeds, or gates were changed. All engine ideas are
  `proposed computational adaptation`/hypotheses requiring public-state
  definitions, hidden-info safety, independent validation, and existing route
  gates.
- No new dependencies, OS tasks, daemons, or paid inference. No existing skill
  duplicated: this layer complements `interdisciplinary-algorithm-discovery`
  (STEM/math/transfer), reliability/statistics, scientific brainstorming/
  critical thinking, literature retrieval, and domain search skills.
- Evidence labels used: established/empirical/replicated, theory, interpretive,
  anecdote/report, speculative analogy, proposed adaptation. Public expert
  reports are not treated as peer-reviewed causal proof or introspection.
- Prior-work guard: repo search found **EX-262 strategic action abstraction**
  (feature-diverse candidate abstraction; inconclusive/no adoption with compute/
  replay caveats). It is cited in the review/applications; candidate-feature/
  recognition hypotheses must be materially distinct and check `related EX-262`
  before any route.
- Rollback: remove this directory, the new skill directory, the
  `humanities_reasoning.py` tool/test, and append a rollback record to
  `docs/research/harness/interventions.jsonl`; no research artifacts are
  modified by the tools.

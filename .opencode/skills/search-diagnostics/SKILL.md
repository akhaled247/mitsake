---
name: search-diagnostics
description: >-
  Frozen-position search, movegen, and endgame diagnostics (throughput, CPU,
  attribution, exact-solve screens). Use for profiling public states or
  prototype diagnostics. Do not use diagnostics alone as a strength or
  promotion claim.
---

# Search diagnostics (evidence, not strength)

Read [`docs/research/METHODOLOGY.md`](../../../docs/research/METHODOLOGY.md).
Diagnostics on frozen public states are valid **exploration or mechanism-
development** evidence. They do not by themselves establish Macondo strength,
keep/revert, or champion defaults, and cannot be converted in place into a
confirmation panel; a materially different development probe or a fresh
prospectively registered confirmation is required.

## Working rules

- Keep diagnostics public-information-safe unless explicitly isolated as a
  privileged-information diagnostic in exploration/development.
- Exploration/development may use local fixtures, diagnostic seeds, adaptive
  cohorts, and timing that exceeds production; record cost/uncertainty and do not
  call it production-ready. Official confirmation uses fresh official seeds and
  matched production timing.
- Prefer isolated APIs (`native_solve_exact_bounded_diagnostic`,
  `native_solve_bag_empty_id_exact`, opt-in modules) so production dispatch and
  defaults stay untouched unless a promotion route explicitly changes them.
- Check integrity first: completeness, legal-action parity, fallback counts,
  state restoration, deterministic RNG where required. Failed integrity stops
  that diagnostic; do not retune on the same invalid cohort as if valid.
- Match hardware/workers/work accounting when comparing. Record wall and CPU
  time separately; a helper watchdog is not thinking time.
- Save raw outputs on disk and retrieve bounded summaries. For durable evidence,
  use `harness_support.py capture` or `snapshot` and `research_evidence.py`.
- Historical candidate closures remain evidence for the tested configuration,
  not a standing ban on other diagnostics. Materially different representations,
  evaluators, activations, objectives, or foundations may justify reconsideration.

Known candidate/cohort results and profiling notes are reachable through
`research_evidence.py search|related|closed` and `scientific_support.py card|reconsider`.
Do not load the old experiment tree or diary by default.

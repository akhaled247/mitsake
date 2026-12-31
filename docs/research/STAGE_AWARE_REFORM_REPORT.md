# Stage-aware research reform report (2026-12-27)

**Status:** implemented and verified (harness methodology/supporting tools only;
no engine/default/seed/session changes; historical evidence preserved).
**Authoritative contract:** `docs/research/METHODOLOGY.md`.
**Transition instructions:** `docs/research/STAGE_AWARE_TRANSITION_2026-12-27.md`.

## Most consequential restrictions discovered

1. **Unconditional confirmation framing in research skills.**
   `scrabble-autoresearch` required one hypothesis, “preregister before
   inferential collection,” “do not repeat FAIL/NO_CANDIDATE/RETIRED_STOP,” and
   restricted games for diagnostic-only slices; `research-to-implementation`
   required “one knob” and preregistration before measured code;
   `scrabble-autonomous-research` made preregistration/statistics central for
   every cycle. Purpose was rigor/seed integrity, but no stage model let
   exploratory or complementary recombination work proceed validly.
2. **`reliability_gate.py check-record` applied strict confirmation requirements
   to every record** (risk tiers, diff audit, matrices, test discrimination,
   review, evidence levels), with no exploration/mechanism-development mode.
   This would reject legitimate informal/expensive/privileged exploratory
   records if used.
3. **`discovery_tools.py validate-proposal` required the full mathematical/
   transfer contract for all proposals**, making exploration proposal validation
   unnecessarily heavy and discouraging divergent/expensive ideas.
4. **`foundation_guard.py admission_check` required identity/comparator/clock
   prerequisites regardless of stage**; exploration manifests could fail before
   any confirmatory need, while production/external ranks needed strict gates.
5. **Historical-closure wording/retrieval blurred candidate closure with
   mechanism exhaustion:** `research_evidence.py` warned “do not retune... closed
   outcome,” `discovery_tools.py` recommendations treated closed directions as
   near-permanent; `negative results`/route docs encouraged not reopening. Valid
   for tested configurations, but risks anchoring/premature rejection.
6. **Confirmed behavior evidence:** fixture evaluation
   (`stage_aware_eval.py`, `stage_aware_reform_results.json`) shows pre-reform
   strict checks rejected the unconventional exploration record, complementary
   mechanism-development record, and lightweight exploration proposal; current
   stage-aware checks admit them while rejecting six bypass/contamination cases.

Observed versus hypothesis: the literal tool rejections and instruction strings
are observed repository facts/tests. Whether the reform increases long-run
discovery or competitive strength is a hypothesis not empirically measured here.

## Implemented changes

- **Authoritative methodology/stages:** `docs/research/METHODOLOGY.md` defines
  exploration, mechanism development, confirmation, promotion; provenance;
  stage transitions; privileged isolation; failure interpretation/material
  differences; independent hypothesis generation; proxy/recoverable-value rules;
  anti-bypass.
- **Stage-aware record gate:** `docs/research/reliability/reliability_gate.py`
  lightweight validation for explicit exploration/mechanism-development records;
  strict legacy/confirmation/promotion checks preserved; rejects confirmation/
  promotion flags, statistics, official seed blocks, high claim levels, missing
  probe/uncertainty/provenance, reconsideration without `material_differences`,
  privileged info without isolation, development/validation seed overlap, and
  held-out contamination.
- **Templates/docs:** added
  `docs/research/reliability/exploration_record_template.json` and
  `mechanism_development_record_template.json`; updated reliability README/records.
- **Stage-aware proposal validation:** `discovery_tools.py validate_proposal(...,
  stage=...)` + CLI `--stage`; stage-proportional contracts, strict default
  confirmation, anti-bypass checks; triggers/diagnostic recommendations and
  protocol/README/skill updated for conditional reconsideration/complementary
  mechanisms/independent generation.
- **Stage-aware admission:** `foundation_guard.py admission` supports explicit
  exploration/mechanism-development diagnostic manifests (identity/comparator
  optional, drift warning) while blocking production/external evidence levels;
  active restrictions still enforced; confirmation/promotion strict preserved;
  foundation README/tests updated.
- **Reconsideration retrieval:** `research_evidence.py` related/closed cards
  report candidate/cohort closure scope, material-difference options and
  warnings; `scientific_support.py` adds matrix reconsideration scope,
  `reconsider <ID>` command, card/briefing notes and regenerated support cache.
- **Reconciled effective instructions:** `AGENTS.md`, `CONSTRAINTS.md`,
  `TASK.md`, `AGENT_CURRENT.md`, `docs/research/README.md`,
  `docs/research/discovery/{PROTOCOL.md,README.md}`, and active skills
  (`scrabble-autonomous-research`, `scrabble-autoresearch`,
  `deepseek-research-reliability`, `interdisciplinary-algorithm-discovery`,
  `research-to-implementation`, `match-experiment`, `engine-strength`,
  `champion-promotion`, `experimental-design`, `statistical-power`) now link
  `METHODOLOGY.md` and separate discovery freedom from confirmation/promotion
  rigor.
- **Transition/reporting:** `docs/research/STAGE_AWARE_TRANSITION_2026-12-27.md`;
  `docs/research/harness/evaluation/stage_aware_eval.py` +
  `STAGE_AWARE_REFORM_EVALUATION.md` + `results.json`; H-019 evidence record.

## Safeguards preserved

No changes to production defaults/adoption authority, official confirmation
seed lifecycle (fresh independent blocks, never reuse consumed/retired),
correctness/regression/native/timing/integration gates, public-information/
restricted-asset boundaries, privileged-information isolation, VCS policy,
active session/worktree/experiment integrity, or historical evidence. Stage
labels cannot carry statistical validation/acceptance/adoption/official seeds;
confirmation/promotion require strict validation; active restrictions still
block restricted exploration manifests. Legacy records without `research_stage`
remain strict by default.

## Verification

- `stage_aware_eval.py`: **11/11** matched behavioral cases; 3 legitimate cases
  newly admitted; 6 bypass/risky cases rejected; 2 valid confirmation fixtures
  preserved.
- Tools tests **43/43**, discovery **37/37**, foundation **13/13** pass; existing
  `M1474_verification.json` still passes strict `check-record`; context hygiene
  **ok=true**; support bundle build/verify **0 errors/0 warnings**.
- Context overhead: bootstrap always-loaded files **+5,437 bytes** (~1.4k
  approx tokens); new `METHODOLOGY.md` 13.4 KB read at stage boundaries;
  selective skill/protocol delta **+31,232 bytes** only when loaded. No new
  dependencies/daemons/services/inference.

## Remaining uncertainties / limitations

- Fixture evaluation cannot establish increased hypothesis diversity,
  reconsideration quality, competitive strength, or allowance savings; these
  require prospective use and future observation. Do not treat counts as success.
- Agents can still misclassify stages outside tool calls; active gates/review
  remain necessary. Historical reports/prose were not rewritten; older guidance
  not load-bearing may retain stale wording until next touch.
- Exact timing/production compliance remains required at confirmation/promotion;
  expensive exploratory mechanisms are allowed only with explicit cost/
  recoverability/optimization-path documentation and integrity isolation.

## Immediate transition

1. Astra: read `METHODOLOGY.md` and `STAGE_AWARE_TRANSITION_2026-12-27.md`; use
   independent hypothesis generation before detailed history, `reconsider <ID>`
   for closed candidates, and `card/family/briefing` bounded retrieval. Propose
   exploratory/complementary/architectural probes freely; label and separate
   confirmation claims. No session reset or current-work interruption.
2. DeepSeek development: label stage at cycle start; use lightweight templates
   for exploration/development, preserve material differences/cost/uncertainty;
   use fresh official seeds/preregistration/audits for confirmation; do not
   bypass stages or alter defaults without promotion authority.
3. Harness: use stage-aware validators (`reliability_gate.py check-record`,
   `discovery_tools.py validate-proposal --stage`, `foundation_guard.py
   admission`); keep historical evidence intact and monitor whether exploration
   actually improves scientific throughput/quality.

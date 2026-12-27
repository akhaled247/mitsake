# Stage-aware research reform — behavioral evaluation

**Date:** 2026-12-27. **Tool/results:** `stage_aware_eval.py` /
`stage_aware_reform_results.json`. No LLM calls, network, or engine execution.

## Matched before/after behavior

“Before” applies the pre-reform unconditional strict confirmation record/proposal
rules; “after” runs the stage-aware validators. These are deterministic fixture
cases, not measurements of scientific success or Astra allowance.

**Result: 11/11 cases passed.**

Newly admitted legitimate work (3):
- `exploration_unconventional_privileged_expensive` — isolated privileged
  oracle, production-timing exceedance, no confirmatory prereqs; previously
  blocked by strict risk-tier/evidence requirements, now accepted as exploration.
- `mechanism_development_complementary_combination` — combined A+B mechanism
  with material difference; previously blocked, now accepted as lightweight
  development with unresolved uncertainty/cost.
- `proposal_exploration_lightweight_contract` — minimal exploration proposal;
  previously failed full math/transfer contract, now accepted with optional-field
  warnings.

Rejected bypass/risky cases (6):
- exploration label carrying official `seed_block`;
- exploration label carrying statistical confirmation block;
- exploration label carrying `implementation_accepted=true`;
- confirmation with overlapping development/validation seed ranges;
- confirmation with held-out contamination flag;
- undeveloped proposal under strict confirmation contract.

Existing valid confirmation workflows preserved (2): strict fixture record and
preregistered fresh-seed statistical record both accepted before and after.

## Regression / integrity verification

- Tools tests (including `test_research_stages.py` and adversarial/known-answer
  corruption tests): **43/43 pass**.
- Discovery tests (including stage-proportional proposal/anti-bypass tests):
  **37/37 pass**.
- Foundation tests (including stage-aware admission and strict legacy
  comparator/restriction/seed checks): **13/13 pass**.
- Existing strict record `docs/research/reliability/records/M1474_verification.json`
  still passes `reliability_gate.py check-record`.
- `context_hygiene.py check`: **ok=true**, errors=[].
- `scientific_support.py verify`: **0 errors / 0 warnings** after regenerating
  support evidence with reconsideration scope fields and `reconsider` command.

## Context/maintenance overhead (vs git base before reform)

Measured across 16 touched always/selectively loaded files:
- Total: 142,400 → 179,069 bytes (**+36,669 bytes**, ~9.2k approx tokens chars/4).
- Default bootstrap files (`AGENTS.md`, `CONSTRAINTS.md`, `TASK.md`,
  `AGENT_CURRENT.md`): **+5,437 bytes** (~1.4k approx tokens chars/4).
- New `docs/research/METHODOLOGY.md`: 13,361 bytes, read at stage boundaries (not
  auto-inserted into prompts).
- Selective skill/protocol deltas: **+31,232 bytes**, loaded only when triggered.

No new daemon, dependency, plugin, service, or inference route; deterministic
tools reuse existing stdlib infrastructure.

## Limitations

- Fixture cases verify enforcement behavior, not whether agents will discover
  more valuable mechanisms; hypothesis/experiment counts are operational
  observations, not success metrics. No competitive-strength or allowance claim.
- Human/agent stage declaration can still be misused outside validators; active
  restrictions, production correctness, seeds, and confirmation/promotion
  approval remain enforced. Historical evidence is preserved and legacy records
  without `research_stage` remain strict by default.

# Autonomy-first transition — behavioral evaluation

**Date:** 2026-12-27. **Tools:** `autonomy_first_eval.py` /
`autonomy_first_results.json`. No LLM calls, network, engine runs, real seed
mutation, or session operations.

## Matched workflow results

**8/8 cases passed.**

| Case | Observed behavior |
| --- | --- |
| `informal_exploration_capture` | One CLI call creates a valid exploration record; date, schema, claim scope, git revision/dirty state, branch, environment, and artifact SHA-256/bytes are captured automatically (9 provenance fields); no preregistration, power, timing, or confirmation fields required. |
| `mechanism_reconsideration_capture` | A failed-mechanism reconsideration with a recorded material difference passes lightweight development validation. |
| `stage_bypass_rejected` | Attempting to attach an official seed block to an exploration record exits nonzero and writes no record. |
| `seed_lifecycle_automation` | Fixture ledger reserves at the next free official seed (ignoring an older retired high-numbered block), rejects overlap, transitions `RESERVED_NOT_INVOKED -> INVOKED_RETIRED -> CONSUMED` only with evidence, and leaves the history intact. |
| `support_discoverability` | `SUPPORT_MANIFEST.md` validates with 25 operations and all referenced paths present; `harness_support.py brief` returns compact state. |
| `historical_evidence_bounded` | `scientific_support.py card M1474` returns ~1.9 KB and `reconsider M1474` ~2.1 KB including material-difference guidance, rather than loading full archives. |
| `confirmation_contamination_rejected` | A valid strict record still passes; overlapping development/validation seeds are still rejected. |
| `instruction_surface_reduction` | Bootstrap mandate/bootstrap documents and overlapping project skills are smaller, contain the autonomy-first mandate, and no longer contain the pre-reform "Preregister before" blocker. |

## Measured instruction/context reduction vs pre-transition `90426b9c`

| Surface | Before | After | Delta |
| --- | ---: | ---: | ---: |
| Always-read bootstrap (`AGENTS.md`, `TASK.md`, `CONSTRAINTS.md`, `AGENT_CURRENT.md`, `AGENT_LOAD_RULES.md`) | 44,658 B | 25,594 B | **−19,064 B (−42.7%)** |
| Seven modified project skills (autonomous research, autoresearch alias, reliability, discovery, search diagnostics, research→implementation, match) | 74,004 B | 31,149 B | **−42,855 B (−57.9%)** |
| Combined (approx chars/4 estimate, not tokenizer count) | 118,662 B | 56,743 B | **−61,919 B (~15.5k approximate tokens if all loaded)** |

The always-read delta is ~4.8k approximate tokens; skill bodies are loaded only
on demand and are not all present in a normal prompt. `SUPPORT_MANIFEST.md`
(5.7 KB) and this evaluation are on-demand.

## Other verification

- `harness_support.py` isolated tests: **7/7 pass** (capture, provenance,
  seed lifecycle/overlap, manifest/filter, brief, failure paths).
- Existing stage/evidence/foundation/workflow/context-hygiene suites pass as
  recorded in the transition report (the full harness evaluation reruns them).
- `context_hygiene.py check`: enforced tighter active-document limits
  (TASK ≤10 KB, AGENT_CURRENT ≤5 KB, AGENTS ≤12 KB, LOAD_RULES ≤5 KB, combined
  TASK+CURRENT ≤14 KB) and required references to `METHODOLOGY.md` and
  `SUPPORT_MANIFEST.md`.
- No real official seed was reserved/transitioned; all seed tests used isolated
  temp ledgers. No engine or default was modified.

## Limitations

- Fixtures verify enforcement and support behavior, not increased long-run
  scientific discovery, competitive strength, or provider-allowance savings.
- Generic candidate-vs-champion orchestration, cost profiling, recoverable-value
  estimation, independent review, and publication remain `PARTIAL` where stated
  in the manifest; no untested one-click capability was claimed.
- A developer can still ignore a recommendation or misdescribe scientific
  intent outside validators; independent review and existing strict gates remain
  necessary for consequential claims.
- The old development session/checkpoint and persistence task were not modified
  or terminated; launching a new session and retargeting persistence remain
  owner actions.

# Stage-aware research reform — transition instructions (2026-12-27)

> **Historical transition note.** The current autonomy-first bootstrap is
> `TASK.md` / `AGENTS.md`; use `SUPPORT_MANIFEST.md` for tool invocation. This
> file records the earlier stage-aware step and remains valid only where it does
> not conflict with current policy.

**Audience:** Astra (scientific/architecture lead) and DeepSeek development agent.
**Read next:** `docs/research/METHODOLOGY.md`. **No session reset or restart is
required.** Preserve in-flight work, dirty files, checkpoints, and active
experiments; adopt this at the next safe research boundary. Current live route
in `TASK.md` / `AGENT_CURRENT.md` / `SESSION_CHECKPOINT.md` remains authoritative.

## What changed

Mitsake now has four prospectively labeled stages:

1. **Exploration** — discover opportunities/anomalies/hypotheses and test
   recoverable-value questions. Informal probes, local fixtures/local seeds,
   unusual observations, combined mechanisms, alternative architectures,
   expensive feasibility probes, and explicitly isolated privileged-information
   diagnostics are permitted. Only lightweight provenance is required; formal
   preregistration, significance/power, minimum sample size, production timing
   compliance, and immediate champion superiority are **not** prerequisites.
2. **Mechanism development** — refine/ablate/interact and establish whether an
   observation can become a credible, realizable improvement. Use lightweight
   records; progressive cost/feasibility analysis is allowed; no confirmation
   claim from development data.
3. **Confirmation** — prospectively preregistered, frozen candidate/config,
   fresh independent official seeds, matched opponent/rules/lexicon/hardware/
   workers/clock, audits, statistical uncertainty, no peeking/tuning or
   post-result criteria changes.
4. **Promotion** — existing production correctness/regression/native/timing/
   integration and adoption authority. Strictly unchanged.

## Practical actions

- **Before work, declare the stage** in the record/artifact (`research_stage`).
- **Exploration/development records:** copy
  `docs/research/reliability/exploration_record_template.json` or
  `mechanism_development_record_template.json` into
  `docs/research/reliability/records/` (or equivalent vault artifact) and run:
  `python docs/research/tools/reliability_gate.py check-record <record.json>`
  Lightweight records require question/probe/observations/uncertainty/artifacts/
  revision-environment; they must not include confirmation statistics, accepted/
  adoption flags, strength-level claims, or official seed blocks.
- **Proposals:** `python docs/research/tools/discovery_tools.py validate-proposal
  --file proposal.json --stage exploration|mechanism_development|confirmation`
  (default strict confirmation). Exploration/development contracts are
  stage-proportional; confirmation retains the full contract.
- **Admission manifests:** add `"research_stage": "exploration"` or
  `"mechanism_development"` to `foundation_guard.py admission` for diagnostic/
  lightweight checks; production/external evidence levels require confirmation/
  promotion and retain all strict checks. Active restrictions still apply.
- **Reconsidering past failures:** historical verdicts stay unchanged for the
  tested configuration/cohort. Use
  `python docs/research/tools/scientific_support.py reconsider <ID>` or
  `research_evidence.py related <ID>`; record a **material difference**
  (representation/objective/evaluator/activation/foundation fix/complement/
  distribution/compute) before new exploration/development. Do not merely retune
  the same failed configuration on the same cohort.
- **Independent hypotheses:** at exploration/synthesis boundaries generate
  hypotheses/candidate mechanisms from neutral facts/constraints **before**
  loading detailed historical conclusions; then retrieve selective contradictory
  evidence and record what was seen when.
- **Seeds:** exploration/development local diagnostics may use explicitly labeled
  local fixtures/local seeds without official ledger blocks; they cannot claim
  strength/confirmation. Official/confirmatory panels and heuristic keep-revert
  matches reserve a fresh block in `docs/plan/benchmark-seeds.md` as before;
  never reuse consumed/retired/forbidden blocks. Never mislabel an official
  panel as exploration.
- **Proxies/cost:** proxy screens are diagnostic unless predictive validity is
  supported. Expensive exploratory mechanisms may be investigated when
  recoverable value and an optimization/conditional path are documented;
  confirmation must still pass matched production timing/compliance.
- **Privileged information:** allowed only explicitly isolated/diagnostic-only
  (`privileged_information: true` + isolation declaration), never production
  inputs, confirmation claims, or training leakage.

## For Astra

Use `docs/research/support/CURRENT_BRIEFING.md` and bounded retrieval
(`scientific_support.py card/family/reconsider`, `research_evidence.py`) rather
than full history. Ask new first-principles/architectural questions freely in
exploration; propose complementary combinations and materially different
reconsiderations. Clearly separate exploratory observations from confirmation
evidence; specify a candidate and prospective design only when ready for
confirmation. Use the support handoff queue for evidence/analysis requests.

## For DeepSeek development

Label the stage at cycle start; you may now run bounded local exploratory/
mechanism-development prototypes and diagnostics without forcing formal
preregistration/power/production-timing gates, while recording sufficient
provenance/uncertainty. Experiment with complementary mechanisms, alternative
architectures, ablations, and optimization paths. Do not consume official seed
blocks or claim strength from exploration; when moving to confirmation, freeze
the candidate and follow existing preregistration/audit/reliability gates.
Never bypass confirmation/promotion or weaken tests/seed/ownership rules.

## Preserved safeguards

No change to production defaults, adoption authority, seed lifecycle for
official confirmations, correctness/regression/native/timing requirements,
public-information/restricted-asset boundaries, confirmation/promotion integrity,
VCS policy, or active session/worktree/experiment integrity. Tools reject stage
misclassification/bypass; historical evidence is preserved, not rewritten.

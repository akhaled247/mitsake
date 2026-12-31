# Constraints — Mitsake strength mission

This file records the non-negotiable correctness, authorization, and production
boundaries. Routine discovery and development should not need to consult it for
permission; the harness and this policy remove procedural obstacles while these
boundaries remain enforced.

## Stage contract

[`docs/research/METHODOLOGY.md`](docs/research/METHODOLOGY.md) is authoritative.

- **Exploration / mechanism development:** lightweight provenance, local
  fixtures/seeds, adaptive probes, coupled changes, alternative architectures,
  expensive recoverable-value work, and explicitly isolated privileged
  diagnostics are allowed. Formal preregistration, power/significance gates,
  minimum samples, production timing, and immediate champion superiority are not
  prerequisites. **No fixed 2,000 ms per-move cap limits development/search**;
  larger/deeper time budgets are allowed for exploration and mechanism work when
  cost/resource use is recorded. Historical 2,000 ms panels remain historical
  evidence, not a universal ceiling. They may not claim strength/adoption,
  consume official seed blocks, or change defaults.
- **Confirmation:** prospective criteria, frozen candidate/config, valid
  controls, matched rules/lexicon/hardware/workers/time, fresh independent
  official seeds, audits, uncertainty, raw artifacts, and no post-result
  criterion changes. Development outcomes never count as independent
  confirmation.
- **Promotion:** all confirmation evidence plus the existing correctness,
  regression, native/backend, timing, integration, and adoption requirements.
  Stage labels never bypass a confirmation or promotion gate.

## Always block

- No secrets in the repo; no weakening tests, thresholds, rules, or gates to get
  a pass; no deleting/skipping tests or hiding failures.
- No champion **default** change without the existing adoption criteria and
  decision record (`CHAMPION_REGISTRY.md`, `DECISION_LOG.md`, and the current
  owner mission). Diagnostic/exploratory success is not promotion authority.
- No strength/adoption claim without preserved artifacts and matched evidence
  under `ai-vault-scrabble/AI_Vault/experiments/`. Proxy, heuristic, or local
  diagnostic results are not Macondo/Quackle strength claims.
- No reuse of forbidden, retired, or consumed seeds. Official blocks follow the
  lifecycle in `docs/plan/benchmark-seeds.md`; local exploratory fixtures/seeds
  must be labeled and cannot be presented as official confirmation.
- No hidden-information access in playable decisions, training, or confirmation.
  Explicitly isolated privileged diagnostics must never leak into production.
- No NASPA contact; NWL23/KLV2 and other restricted assets stay local and are
  never transferred to external services or cloud requests.
- No paid inference/fallback, new dependencies, executable plugins/extensions,
  OS scheduled tasks, restricted-data export, or subagents without explicit
  authorization. Preserve unrelated work and worktree state.

## Correctness and validation

Use the minimum sufficient check for the claim:

- Focused changed-surface tests while iterating on prototypes and exploration.
- Before retaining, committing, or promoting engine changes, run the applicable
  correctness gate in `mitsake/` with `mitsake/.venv`: targeted tests, then the
  full pytest/native gate unless the documented baseline-failure exception
  applies. Rust changes also run the relevant `cargo test` suite; rebuild native
  with `maturin develop --release` when required.
- A pre-existing baseline failure does not force a revert by itself only when:
  (1) the same node fails on the frozen baseline with the same command, (2) the
  candidate adds no new failures/skips/suppressions, (3) changed-surface tests
  pass, and (4) the baseline failure is named in the cycle evidence.
- Confirmation/promotion claims additionally require the route-required
  artifacts, audits, statistical treatment, timing evidence, and independent
  verification. Missing required metrics fail that claim.
- Correctness is a hard boundary; performance or playing-strength gains never
  excuse an incorrect engine.

## Production promotion and strength evidence

- The competitive target is fair external play (pinned Macondo/Quackle or other
  serious opponents) with matched rules, lexicon, hardware, workers, and
  game-total thinking time; match points are primary and spread is supporting.
  Heuristic panels are regression/pre-screen signals only.
- Promotion authority, adoption bars, and any efficiency objective are defined
  by the owner mission, `champion-promotion`, `engine-strength`, and the
  decision log; do not invent a weaker bar after seeing results.
- Follow [`docs/research/workflow/VERSION_CONTROL_POLICY.md`](docs/research/workflow/VERSION_CONTROL_POLICY.md)
  for commits: Conventional Commits, no AI/co-author attribution, explicit
  paths, no history rewrite, and `main` integration only through owner-controlled
  review.
- Automated safeguards include `reliability_gate.py`, `foundation_guard.py`,
  `discovery_tools.py`, `.githooks/`, and version-control checks. If an automated
  gate rejects an action, fix the action or the underlying evidence; do not
  bypass the gate.

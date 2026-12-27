# Constraints — scrabble strength initiative

Last reviewed: 2026-12-27 (stage-aware research methodology: exploration and
mechanism development are permissive with provenance; confirmation and promotion
retain rigorous gates; see `docs/research/METHODOLOGY.md`, owner mission
`docs/plan/mitsake-integration-efficiency-mission.md`, and `docs/intent/scrabble-ai.md`).

**Mission (mitsake):** Become the **strongest open-source Scrabble engine** on fair Macondo panels (ladder through simming/elite). Heuristic panels are **regression guardrails**, not the primary promotion court for engine-vs-engine leadership.

**Stage-aware validation:** Four prospectively labeled stages — exploration,
mechanism development, confirmation, promotion. Exploration and mechanism
development need lightweight provenance (question/mechanism/observations/
uncertainty/artifacts/revision) and are not blocked by preregistration,
statistical significance, minimum n/power, production timing compliance, or
champion-superiority prerequisites. They may investigate unusual observations,
reconsider with a recorded material difference, combine mechanisms, prototype
alternative architectures, run expensive recoverable-value probes, and use
explicitly isolated privileged-information diagnostics. They must not claim
strength/adoption, reserve/consume official seed blocks, or change defaults.
Confirmation requires all rigorous existing requirements (prospective design/
preregistration, fixed candidate/config, fresh independent official seeds,
matched opponent/lexicon/rules/hardware/workers/time, audits, statistical
uncertainty, provenance, no post-result criterion changes). Promotion requires
all existing correctness/regression/native/backend/timing/integration/adoption
criteria. Stage labels never bypass confirmation/promotion; see
`docs/research/METHODOLOGY.md` and the stage-aware validators (`reliability_gate.py`,
`discovery_tools.py`, `foundation_guard.py admission`).

## Floor (always block)

- Loop exit (DONE or HALTED): owner-facing reply includes **Plain language summary** + **What you should do next** per `docs/archive/tasks/loop-exit-report-template.md`.
- No secrets in repo; no weakening thresholds in this file to pass a gate.
- No new test skips, deleted tests, or linter suppressions to clear failures.
- No champion **default** changes without vault adoption criteria (`CHAMPION_REGISTRY`, `DECISION_LOG`).
- No strength or adoption claims without artifact JSON + results md under `ai-vault-scrabble/AI_Vault/experiments/` (vault only — engine code in `mitsake/`).
- Do not change research criteria after seeing results; new behavior needs a new `EX-###` or documented fast-path.
- Forbidden benchmark seeds: `docs/plan/benchmark-seeds.md`.

## Enforced with numbers

Scoped engineering commits require applicable correctness checks. External strength milestones and paper findings are unnecessary for routine engineering commits.


Apply the **route- and stage-required** row, not every row every cycle. Exploration/mechanism-development local diagnostics need only focused changed-surface checks and lightweight provenance; they are not confirmation evidence. Frozen-position diagnostics use the stage/route-required checks only; no-games / no-official-seed limits on a diagnostic are **stage/route-scoped** and do not permanently ban matches or exploration. Confirmation/promotion strength/adoption uses the named panel with its n, CI, matched-time bars and fresh official seed block unchanged.

Use a minimum-sufficient validation funnel: focused changed-surface checks for implementation, exploration, and exploratory measurement; the full unit suite only when retaining, committing, or promoting (or when a preregistered measurement-specific risk requires it). A measurement-only panel is not, by itself, a reason to rerun the full suite. Do not require exhaustive validation coverage for exploratory choices; report the remaining uncertainty. Preserve all registered confirmation strength, integrity, seed, and adoption criteria unchanged.

| Check | When | Command | Pass |
| --- | --- | --- | --- |
| Unit suite | Retain, commit, or promote (unless exception below) | `cd mitsake` then `python -m pytest --tb=line --override-ini addopts= -q` | exit 0, or documented baseline-failure exception |
| Targeted correctness | Inner iteration and diagnostics | focused `pytest -k` / `cargo test` covering the changed surface | those nodes pass; candidate must not add new failures |
| SC-1 P0 panel (ENABLE legacy) | Live route measures ENABLE strength or adoption | `match_eval` 40 games `seed=20261601`, guard default | mean spread > champion baseline; paired Δ CI lower > 0 vs legacy |
| SC-1 P0 panel (NWL23 guardrail) | Live route measures NWL23 heuristic guardrail | `run_strength_panel.py --base-seed 20262231 --games 40 --search-engine rust` (default lexicon) | measure-only; artifact + results md (**EX-090**); no default promotion |
| Match wall (optional) | When a 40-game main is actually run | logged in artifact | combined wall ≤ 1200 s projected for 40-game main per vault |

Do not shrink `n`, CI bounds, or matched thinking-time requirements to pass a candidate.

## Exceptions

### Pre-existing baseline failure

Do not revert or refuse a candidate **solely** because a test already fails on the frozen baseline. Retain/measure is allowed only if the same cycle shows:

1. The failing node fails on the frozen baseline (committed tree or pinned baseline bundle) with the same command.
2. The candidate adds **no** new failures, skips, or suppressions versus that baseline run.
3. Targeted tests for the changed surface pass.
4. The baseline failure is **named** in the cycle artifact (and TASK/AGENT_CURRENT closeout if routing). Missing fields still fail.

This does not authorize deleting tests, weakening strength/uncertainty bars, champion default changes, or treating a candidate-caused failure as pre-existing.

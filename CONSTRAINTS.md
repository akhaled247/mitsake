# Constraints — scrabble strength initiative

Last reviewed: 2026-12-26 (active mission: maximize validated playing strength
under fair clocks; see `docs/plan/mitsake-integration-efficiency-mission.md` and
`docs/intent/scrabble-ai.md`).

**Mission (mitsake):** Become the **strongest open-source Scrabble engine** on fair Macondo panels (ladder through simming/elite). Heuristic panels are **regression guardrails**, not the primary promotion court for engine-vs-engine leadership.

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


Apply the **route-required** row, not every row every cycle. Frozen-position diagnostics use the preregistered checks only; no-games / no-official-seed limits on a diagnostic are **route-scoped** and do not permanently ban matches. Keep/retain/promote uses the unit suite (or the baseline-failure exception). Strength/adoption uses the named panel with its n, CI, and matched-time bars unchanged.

Use a minimum-sufficient validation funnel: focused changed-surface checks for implementation and exploratory measurement; the full unit suite only when retaining, committing, or promoting (or when a preregistered measurement-specific risk requires it). A measurement-only panel is not, by itself, a reason to rerun the full suite. Do not require exhaustive validation coverage for exploratory choices; report the remaining uncertainty. Preserve all registered strength, integrity, seed, and adoption criteria unchanged.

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

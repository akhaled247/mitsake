# Constraints — scrabble strength initiative

Last reviewed: 2026-10-18 (mission: strongest engine vs Macondo ladder; see `docs/intent/scrabble-ai.md`)

**Mission (mitsake):** Become the **strongest open-source Scrabble engine** on fair Macondo panels (ladder through simming/elite). Heuristic panels are **regression guardrails**, not the primary promotion court for engine-vs-engine leadership.

## Floor (always block)

- Loop exit (DONE or HALTED): owner-facing reply includes **Plain language summary** + **What you should do next** per `tasks/loop-exit-report-template.md`.
- No secrets in repo; no weakening thresholds in this file to pass a gate.
- No new test skips, deleted tests, or linter suppressions to clear failures.
- No champion **default** changes without vault adoption criteria (`CHAMPION_REGISTRY`, `DECISION_LOG`).
- No strength or adoption claims without artifact JSON + results md under `ai-vault-scrabble/AI_Vault/experiments/` (vault only — engine code in `mitsake/`).
- Do not change research criteria after seeing results; new behavior needs a new `EX-###` or documented fast-path.
- Forbidden benchmark seeds: `docs/plan/benchmark-seeds.md`.

## Enforced with numbers

| Check | Command | Pass |
| --- | --- | --- |
| Unit suite | `cd mitsake` then `python -m pytest --tb=line --override-ini addopts= -q` | exit 0 |
| SC-1 P0 panel (ENABLE legacy) | `match_eval` 40 games `seed=20261601`, guard default | mean spread > champion baseline; paired Δ CI lower > 0 vs legacy |
| SC-1 P0 panel (NWL23 guardrail) | `run_strength_panel.py --base-seed 20262231 --games 40 --search-engine rust` (default lexicon) | measure-only; artifact + results md (**EX-090**); no default promotion |
| Match wall (optional) | logged in artifact | combined wall ≤ 1200 s projected for 40-game main per vault |

## Exceptions

None.

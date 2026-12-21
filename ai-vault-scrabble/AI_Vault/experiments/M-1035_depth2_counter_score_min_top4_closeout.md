# M-1035 closeout — GATES_FAILED / NO ADVANCE

**Status:** CLOSED **GATES_FAILED** / **NO ADVANCE** / **SCOPED REVERT** (2026-12-13). Recovery execute after M-1034 **INTERRUPTED_NO_INFERENCE**. Profile `M-1035_profile.json` / `M-1035_profile.md`; logs `M-1035_execute_stdout.log`, `M-1035_execute_stderr.log`; process `M-1035_process_status.json`. `counter_score_min_top4` engine hunks **scoped-reverted**; runner/tests/prereg retained.

## Verdict (preregistered gates)

| Gate | Result |
| --- | --- |
| Repeatable actions | **pass** |
| Completed work (768 sims, no cap/fallback) | **fail** (unequal `depth2_trials_full` / cap hits on subset) |
| Control counter-min activation **0** | **pass** |
| Treatment activation ≥6/12 | **pass** (**12/12**) |
| Root action change ≥3/12 | **fail** (**0/12**) |
| Mean held-out regret reduction ≥0.25 | **fail** (**0.0**) |
| Wall geomean ≤1.35 | **pass** (**1.065**); worst **1.289** |

**`all_pass`:** **false** → **NO ADVANCE**, scoped revert, no opt-in retain, no default, no commit.

## Execute evidence

- Wall time **~883 s**; exit code **1** (gate failure, clean completion).
- Fixtures **103510007–103510117** **retired** for this mechanism; **no** **103410xxx** reuse.

## Disposition

- **No** Macondo / official seeds (**20301475** unchanged).
- Not Macondo or game strength evidence.
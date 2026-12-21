# M-1022 closeout — GATES_FAILED / NO ADVANCE

**Status:** CLOSED **GATES_FAILED** / **NO ADVANCE** (2026-12-13). Profile `M-1022_profile.json` / `M-1022_profile.md`. M-1022 `spread_min_top4` engine hunks **scoped-reverted**; runner/tests/prereg retained.

## Verdict (preregistered gates)

| Gate | Result |
| --- | --- |
| Completed work (768 sims, no cap/fallback) | **pass** |
| Repeatable actions | **pass** |
| Control spread-min activation **0** | **fail** (runner delta bug; see below) |
| Treatment activation ≥6/12 | **pass** (12/12) |
| Root action change ≥3/12 | **fail** (**1/12**) |
| Mean held-out regret reduction ≥0.25 | **pass** (**+0.752**) |
| Wall geomean ≤1.35 | **pass** (**1.188**); worst **1.334** |

**`all_pass`:** **false** → **NO ADVANCE**, no opt-in retain, no default, no commit.

## Instrumentation note

First execute used `act_after - act_before` while native resets the activation counter at each depth-2 `choose()` entry, producing **negative** control deltas after treatment arms. That invalidates the registered control-zero gate on that run; treatment activation and effect/cost metrics remain descriptive. Runner updated post-run to use post-`choose()` counter only for any future replay (not re-executed this cycle).

## Disposition

- Fixtures **102210007–102210117** retired for this mechanism.
- **No** Macondo / official seeds invoked (**20301475** unchanged).
- Not Macondo or game strength evidence.
# M643 disposition: protected-core Pareto fringe

**Status: incomplete because the registered full-action oracle exceeded the compute budget.** The candidate mechanism is unadjudicated. No playing-strength claim or production/default/champion change follows.

## Cohort and integrity

The frozen public-only selector produced 64 eligible states from 64 distinct NWL23 self-play games, exceeding the preregistered 24-game minimum. The cohort contains the acting rack and public combined unseen multiset, but no opponent rack or bag order. Its 64 states contain 64,502 legal root actions. Candidate selector tests passed: the control exactly matched the existing `equity4_score8` selector, and the treatment retained its protected eight-action core, remained unique, and was deterministic.

The one-reply runner completed one state (seed 64310001, ply 8): 386 root actions evaluated against eight common rack worlds, or 3,088 action/world reply enumerations, in 81.21 seconds. The frozen full cohort requires 516,016 such enumerations. Linear projection from the observed rate is approximately 13,574 seconds (3.77 hours), exceeding the preregistered 1,800-second cap. The run was stopped after that complete state. The partial output and its single-state values are preserved but intentionally not analyzed. No bootstrap or mechanism gate was run.

This is a compute-feasibility failure in the registered evaluation procedure, not evidence for or against the Pareto-fringe hypothesis. A subsequent study must use a materially faster exact immediate-reply calculation, verify its max-equity parity, preregister again, and use fresh local seeds. Do not tune this candidate against the partial state or reuse any M643 seeds. No Macondo seeds were consumed; the next external seed remains 20271223.

## Reproduction and artifacts

Run the unit checks from `mitsake` with:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_m643_protected_core_pareto.py -q
```

The frozen pipeline entry point is `mitsake/scripts/m643_protected_core_pareto.py`; its stages are `collect`, `freeze`, `oracle`, and `analyze`. Do not rerun `collect` or `oracle` on M643 seeds. The cohort, freeze, partial outcomes, and machine-readable disposition are adjacent to this report. Hashes and exact counters are recorded in `M-643_partial_run_disposition.json`.

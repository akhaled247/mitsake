# M454 results: inverted internal score tie-break

## Outcome

The 15 fresh mobility games on seeds `20267610-20267624` completed in 312.276 seconds. Public integrity/privacy audit passed and found 26 eligible high-branch rows across 12 game groups. The frozen paired analysis and baseline repeatability checks completed all rows in 60.474 seconds.

Every baseline/treatment pair returned legal actions and identical exact utility; the repeated baseline returned identical node counts/utility. The treatment geometric-mean node ratio was **0.976**, and only **4/12 groups** improved. It failed both preregistered gates (<=.85 ratio and >=10 improving groups).

The effect was highly position-dependent: one root fell from 96,643 nodes to 2,769, while another grew from 3,753 to 56,803. Treat the 6/7 M453 result as non-generalizing. No conditional rule may be tuned on M454; no strength inference or default change follows.

## Interpretation and next direction

Static internal score tie-breaks are not reliable across fresh groups, whether score-favorable or inverted. Their large position-level swings confirm that alpha-beta search cost depends on move interactions, not a universally good immediate-score direction. Keep the solver's mode 0 as the production default. The next structurally different candidate should order root actions by a shallow minimax response estimate (two-ply opponent reply values), then let the unchanged exact solver verify the result. Develop it on a fresh training cohort; require independent confirmation before any strength evaluation.

## Reproduction

```powershell
cd C:\GitHub\scrabble
mitsake\.venv\Scripts\python.exe mitsake\scripts\m454_generator_supervisor.py --preflight
mitsake\.venv\Scripts\python.exe mitsake\scripts\m454_generator_supervisor.py
mitsake\.venv\Scripts\python.exe mitsake\scripts\m454_public_audit.py
mitsake\.venv\Scripts\python.exe mitsake\scripts\m454_inverted_internal_order_analysis.py --preflight
mitsake\.venv\Scripts\python.exe mitsake\scripts\m454_inverted_internal_order_analysis.py
```

The 24-input freeze and row-level result artifact are preserved.

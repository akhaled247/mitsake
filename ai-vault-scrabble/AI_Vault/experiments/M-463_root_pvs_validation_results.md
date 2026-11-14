# M463 results: fresh validation of root PVS

## Cohort and audit

Twenty fresh mobility-policy validation games (seeds 20267685-20267704) completed in four batches in 400.034 seconds. Public audit passed with 958 decision rows and 19 eligible high-branch exact positions across 14 game groups. Exact action/utility analysis opened only after the preregistered eight-group gate passed.

## Paired exact timing

All 19 PVS choices were legal and had the same exact utility as baseline. PVS mode 13 versus baseline mode 0:

- Wall-time geometric mean ratio: 0.8513.
- Node-count geometric mean ratio: 0.8229.
- Faster groups: 12/14.
- Worst group wall ratio: 1.089.
- Frozen validation gate: passed.

This independently confirms the exact-search timing effect on fresh positions. It is not a game-strength result and does not justify a default change.

## Decision

Advance to a bounded-decision development diagnostic. The fair EX-182 Macondo panel normally calls the unbounded exact solver; timed decisions use a separate bounded native solver. To establish practical timed value, PVS must also improve the bounded solver's completion/decision quality under equal fixed budgets. Keep root mode 0 as default pending that work and the existing strength/promotion gates.

Reproduction: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m463_generator_supervisor.py --preflight`, followed by its frozen collector, `m463_public_audit.py`, and the validation analyzer.

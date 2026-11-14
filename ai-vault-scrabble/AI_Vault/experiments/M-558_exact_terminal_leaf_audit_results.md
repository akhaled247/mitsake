# M558 results: exact terminal leaf extraction

**Status: terminal-leaf extraction gate passed.** The runner reconstructed all 96 registered type × root action × bag draw × JELL reply states through Mitsake's real game transitions. It generated every legal continuation play and applied each play that used the entire root rack. All 24 such actions ended the game with `playout` and a settled score; no source payoff values were used.

The exact terminal spreads form a clean type-conditioned pattern:

| Root rack type | DITZ | JELL reply | Immediate go-out | Final root spread |
|---|---|---|---|---:|
| M-rack | 8K | 14B | MONKEYS | +54 |
| M-rack | H11 | 14B | MONKEYS | 0 |
| D-rack | 8K | N2 | DONKEYS | 0 |
| D-rack | H11 | N2 | DONKEYS | +54 |

Each row occurred in six distinct rack variants. The other 72 states had no immediate whole-rack go-out. Their continuation values remain unknown; this experiment does not label them losses. So the result supplies exact, spread-valued terminal leaves but not a complete payoff table or equilibrium.

All 13 frozen hashes matched after evaluation. No competitive seeds, engine changes, strength claims, or champion/default changes.

Reproduce from repository root:

```powershell
mitsake/.venv/Scripts/python.exe mitsake/scripts/m558_exact_terminal_leaf_audit.py
```

Artifacts: preregistration, freeze, raw `M-558_exact_terminal_leaf_audit.json`, `M-558_terminal_outcome_summary.json`, and integrity audit.

**Next:** use the verified terminal leaves to construct a partial payoff game with explicit unknown intervals for the 72 nonterminal states. Test whether any policy or exploitability conclusion is invariant to all feasible nonterminal values. If not, identify the smallest nonterminal subset whose exact or bounded evaluation can change the result; do not fill unknown cells with the paper's win/tie/loss assumptions.

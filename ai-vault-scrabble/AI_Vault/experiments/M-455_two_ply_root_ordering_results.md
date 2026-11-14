# M455 results: two-ply minimax root ordering

## Outcome

Ten fresh mobility-policy training games on seeds `20267625-20267634` completed in 181.772 seconds. Public audit passed and produced 15 eligible high-branch exact states across eight game groups. The paired comparison completed in 5.325 seconds; every mode returned a legal action and exact utilities matched on all rows.

The two-ply prepass lowered full-search node count substantially: geometric-mean node ratio **0.657** (34.3% fewer nodes). But it did not meet the wall-time/group gates: geometric-mean end-to-end wall ratio **0.964** (3.6% faster) and only **2/8 game groups** improved on their macro time. The preregistered gate required <=.90 and at least 7/10 groups.

One difficult state improved from 8,767 nodes / 621ms to 330 nodes / 106ms. On many easier states, the shallow prepass added 10-30ms without reducing full-search nodes. Thus the estimate can improve pruning but usually costs more than it saves on this source mix.

## Interpretation

The shallow minimax ordering mechanism is real in node-count terms, but the full prepass is not yet a general runtime win. Do not promote or tune thresholds on this cohort. A promising follow-up is to bound the prepass work by evaluating only a small, frozen prefix of root actions and then searching the complete legal root list exactly; this tests whether selective information captures most of the node reduction at lower cost. Exact move quality and playing strength remain untested.

## Reproduction

```powershell
cd C:\GitHub\scrabble
mitsake\.venv\Scripts\python.exe mitsake\scripts\m455_generator_supervisor.py --preflight
mitsake\.venv\Scripts\python.exe mitsake\scripts\m455_generator_supervisor.py
mitsake\.venv\Scripts\python.exe mitsake\scripts\m455_public_audit.py
mitsake\.venv\Scripts\python.exe mitsake\scripts\m455_two_ply_root_order_analysis.py --preflight
mitsake\.venv\Scripts\python.exe mitsake\scripts\m455_two_ply_root_order_analysis.py
```

The 23-input freeze and row-level results JSON are preserved. Baseline root ordering remains the default.

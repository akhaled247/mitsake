# M453 results: internal exact-search ordering

## Outcome

Ten fresh mobility games on seeds `20267600-20267609` completed in 189.698 seconds. Public audit passed; 16 high-branch exact states across seven game groups qualified. The frozen four-mode native analysis completed in 110.980 seconds. Every mode returned a legal action with identical exact utility on every row.

| Internal order | Geometric mean node ratio | Median row ratio | Improving groups |
|---|---:|---:|---:|
| Baseline history/generator | 1.000 | 1.000 | — |
| History primary, actor-favorable score breaks ties | 2.641 | 2.287 | 0/7 |
| Actor-favorable score primary, history breaks ties | 30.483 | 16.758 | 0/7 |
| History primary, actor-unfavorable score breaks ties | 0.754 | 0.999 | 6/7 |

The two favorable-score internal priors were harmful, with one score-primary state taking 669,222 nodes and 42.6 seconds versus 1,072 nodes and 0.144 seconds at baseline. Unexpectedly, the preregistered inverted tie-break reduced the geometric mean node count by about 25% and improved six of seven game groups, narrowly missing the preregistered seven-group consistency gate. All exact values remained unchanged.

## Interpretation

The planned favorable-score hypothesis failed. The inversion is a useful, unconfirmed stepping stone: lower immediate score first for a maximizing side (and higher score first for a minimizing side) may surface blocking or stuck-rack continuations early, improving alpha-beta cutoffs. This matches the qualitative Scrabble endgame issue noted by Macondo's author, but this 16-position sample is still small and comes from seven games. Do not promote it or tune on these rows. Preregister a fresh held-out test of the single inverted tie-break against baseline.

## Reproduction

```powershell
cd C:\GitHub\scrabble
mitsake\.venv\Scripts\python.exe mitsake\scripts\m453_generator_supervisor.py --preflight
mitsake\.venv\Scripts\python.exe mitsake\scripts\m453_generator_supervisor.py
mitsake\.venv\Scripts\python.exe mitsake\scripts\m453_public_audit.py
mitsake\.venv\Scripts\python.exe mitsake\scripts\m453_internal_order_analysis.py --preflight
mitsake\.venv\Scripts\python.exe mitsake\scripts\m453_internal_order_analysis.py
```

The 22-input freeze and row-level output are preserved. The solver option defaults to internal mode 0; no production callers opted into another mode.

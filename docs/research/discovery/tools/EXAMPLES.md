# Tool input examples (deterministic discovery_tools.py)

All commands print JSON to stdout and are read-only. Numeric values may be JSON
numbers or exact rational strings like `"3/5"`.

## Exact Bayes (`bayes`)

```json
{
  "prior": {"A": "0.5", "B": "0.5"},
  "likelihood": {
    "A": {"obs1": "0.8", "obs2": "0.2"},
    "B": {"obs1": "0.3", "obs2": "0.7"}
  },
  "observation": "obs1"
}
```
Use `"observations": ["obs1", "obs2"]` for sequential updates. Prior and each
likelihood row must sum to 1; posterior rational fractions are printed.

## Expected value / lower-tail CVaR (`ev`)

```json
{
  "cvar_alpha": "0.25",
  "actions": [
    {"name": "safe", "states": [{"state": "all", "prob": "1", "payoff": "2"}]},
    {"name": "risky", "states": [
      {"state": "win", "prob": "0.5", "payoff": "5"},
      {"state": "lose", "prob": "0.5", "payoff": "-1"}
    ]}
  ]
}
```
Each action's probabilities must sum to 1. `lower_cvar` is the exact
probability-weighted mean of the worst `alpha` mass.

## Value of sample information (`evsi`)

```json
{
  "states": [{"name": "s0", "prior": "0.5"}, {"name": "s1", "prior": "0.5"}],
  "actions": [
    {"name": "a0", "payoff": {"s0": "1", "s1": "0"}},
    {"name": "a1", "payoff": {"s0": "0", "s1": "1"}}
  ],
  "signals": [
    {"name": "z0", "likelihood": {"s0": "0.8", "s1": "0.2"}},
    {"name": "z1", "likelihood": {"s0": "0.2", "s1": "0.8"}}
  ]
}
```
For each state, signal likelihoods must sum to 1. Reports EV without/with signal
and exact EVSI.

## Proposal contract (`validate-proposal`)

Example passing proposal:
`docs/research/discovery/evaluation/results/E2_enhanced.json` (has extra `sources`
field, which the validator ignores). Required fields are listed in
`.opencode/skills/interdisciplinary-algorithm-discovery/references/mathematical-reformulation.md`.
Use `--require-transfer` to require all 10 transfer fields.

## Stagnation scan (`triggers`)

```powershell
python docs/research/discovery/tools/discovery_tools.py triggers --experiments docs/research/EXPERIMENTS.jsonl --window 10
```
Read-only; emits trigger IDs, evidence, severity, direction summary, parse issues,
and a non-interrupting recommendation.

# M451 results: exact endgame root ordering

## Outcome

The native exact solver compiled with an opt-in root-order mode. Only the nine M447 training states from five games were used; no M447 validation, M450 positions, or test split was read. Baseline node counts and utilities matched the archived M449 results exactly. All four modes returned legal moves with identical exact utility on every state.

| Root ordering | States with fewer nodes | Median node ratio | Geometric mean node ratio |
|---|---:|---:|---:|
| Current generator/history baseline | — | 1.000 | 1.000 |
| Actor-favorable immediate score first | 9/9 | 0.746 | 0.427 |
| Rack-out, then tiles played, then favorable score | 9/9 | 0.746 | 0.566 |
| Actor-favorable immediate score last (inversion) | 2/9 | 1.707 | 1.596 |

The simple actor-aware score-first order cut the geometric mean node count by about 57% on these development states. Reversing the order increased it by about 60%, showing strong root-order sensitivity. The rack-out/tiles-first composite also reduced nodes but less than score-first. Search utilities and legal-action checks were unchanged. No move strength or game outcome was tested.

## Interpretation

This supports a causal mechanism in the development corpus: initial root order controls alpha-beta bounds, and the current empty-history root inherits generator order. The result is promising but only nine positions from five related game groups. It is not promotion evidence and does not justify changing the default. Treat actor-score-first as the single frozen M452 candidate; do not tune its ordering key on the confirmation positions.

## Build and reproduction

```powershell
cd C:\GitHub\scrabble\mitsake\scrabble_native
cargo check
cd C:\GitHub\scrabble\mitsake
.\.venv\Scripts\python.exe -m maturin develop --release
cd C:\GitHub\scrabble
mitsake\.venv\Scripts\python.exe -m py_compile mitsake\scripts\m451_exact_root_ordering.py
mitsake\.venv\Scripts\python.exe mitsake\scripts\m451_exact_root_ordering.py
```

The option is explicit and defaults to baseline mode `0`; production callers were not changed. The row-level artifact is `M-451_root_ordering_results.json`.

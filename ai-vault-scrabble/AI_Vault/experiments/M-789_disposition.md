# M789 disposition: game-level time bank screen

**Status:** complete paired screen; no advancement, confirmation, or promotion.

## Collection and integrity

All five preregistered clusters, seeds 20297456-20297460, completed with both arms integrity-passed. The alternating arm order was preserved; both seat-swapped games in every arm used the same pairing key and opposite starting seats. The frozen collector recorded `ALL_CLUSTERS_COMPLETED`. No cluster was retried, no outcome was omitted, and no source or threshold changed during collection.

The single preregistered aggregate command stopped before writing an artifact because its frozen analyzer checked `games_detail.game_index`; the frozen panel schema names that field `index`. This was an analyzer/schema mismatch, not a panel-integrity failure. The frozen `m789_aggregate.py` was not edited and its SHA-256 remains `4c05933e19edd22d162d1d093fb3067e8e110f2ce04ac10cb5ab07edd9fdbe81`. A transparent recovery analyzer, `mitsake/scripts/m789_aggregate_recovery.py`, changes only that field lookup, additionally asserts a shared pairing key and opposite `agent_a_starts` values, and applies the same preregistered calculations and gates. The resulting one-shot artifact is `M-789_aggregate.json`; it contains hashes of every source panel and process record.

## Results

- Treatment-minus-control mean spread by independent seed cluster: **+19.9 points**, Student-t 95% CI **[-88.96, +128.76]** (n=5). This is a noisy positive point estimate, not evidence of superiority; the lower bound is negative and the preregistered advancement gate fails.
- Treatment absolute mean spread: **-27.7** across ten games. It did not cross the registered crushed threshold of -40, but that does not establish acceptable strength.
- Bank/fixed Mitsake decision-wall ratio: **1.161**, 95% CI **[1.141, 1.181]**.
- Bank/fixed whole Mitsake process CPU ratio: **1.154**, 95% CI **[1.132, 1.175]**.
- Thus the treatment used about 16% more decision wall and 15% more process CPU, while strength remained inconclusive. It does not meet the current owner objective of supported competitive superiority with lower total thinking time.

Cluster deltas were +30.0, -84.5, +88.5, +118.5, and -53.0. Their mixed signs and wide interval are consistent with substantial position/game variance. Do not describe the +19.9 mean as a verified gain, and do not use these data to tune or confirm a variant on the same seeds.

## Interpretation and next work

The experiment implemented the proposed cross-decision transfer and passed its game-level integrity checks, but the registered competitive gate failed and measured resource use increased. This rejects advancement of this exact treatment under the current strength-versus-total-thinking-time objective; it does not prove all game-clock allocation methods are ineffective. Do not repeat this policy unchanged or promote it. Keep it opt-in and preserve champion/defaults.

Return to the highest-ranked untested integration in the source gap audit: confidence-based simulation stopping and elimination. Before reserving seeds, inspect the pinned Macondo stopping rule and Mitsake's active search loops, distinguish win-probability utility from spread utility, and preregister a mechanism-level correctness/calibration study plus a bounded competitive screen. M789 seeds are consumed and must never be reused.

## Reproduction and artifacts

From `mitsake/`:

```powershell
& .\.venv\Scripts\python.exe .\scripts\m789_aggregate_recovery.py --execute
```

The historical seed block is retired and must not be replayed. The aggregate recovery command is one-shot and refuses to overwrite its output. Frozen collection source and all raw panels, turn traces, helper traces, process records, and startup logs remain under `AI_Vault/experiments/M-789_*`.

Frozen aggregator hash: `4c05933e19edd22d162d1d093fb3067e8e110f2ce04ac10cb5ab07edd9fdbe81`.
Recovery analyzer hash: `68efea3fb43ee47954655231ac750ec0251716b3c614715213607a19444c0871`.


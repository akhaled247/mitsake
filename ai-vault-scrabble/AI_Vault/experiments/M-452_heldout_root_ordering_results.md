# M452 results: held-out exact root ordering

## Outcome

The frozen comparison completed on all 19 M450 positions across 13 fresh game groups in 10.930 seconds. The M450 baseline node counts matched the archived analysis on every position. Baseline and actor-score-first returned legal actions with identical exact utility on every pair.

The treatment geometric-mean node ratio was **0.968**, a 3.2% reduction. It improved the game-macro mean log node ratio in **6/13 groups**, below the preregistered minimum of 10/13; the required ratio <=0.85 also failed. No retries or tuning were performed.

## Interpretation

M451's large development gain did not generalize to this held-out position cohort. Root ordering clearly changes alpha-beta work, but actor-score-first alone is not a sufficiently reliable general speedup. Keep the mode opt-in for research and leave the production default at baseline. Exact utilities were unchanged, so this is a search-cost result only; no playing-strength claim follows.

Do not tune a context switch on M452. Next test a materially different mechanism on fresh development positions: use shallow search/PV information to order internal nodes, where the current solver's dynamic history table starts empty, rather than applying a static root-only score order.

## Reproduction

```powershell
cd C:\GitHub\scrabble
mitsake\.venv\Scripts\python.exe mitsake\scripts\m452_heldout_root_ordering.py --preflight
mitsake\.venv\Scripts\python.exe mitsake\scripts\m452_heldout_root_ordering.py
```

The 26-input freeze and row-level paired JSON are preserved with this report.

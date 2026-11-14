# M449: Exact endgame complexity discovery

## Question and competing explanations

M448 found zero timeout activations on 22 validation states even though every state had candidate slate width at least 16. The slate is a ranked root shortlist, whereas exact search traverses legal moves recursively. This development-only diagnostic compares four explanations for exact-search cost:

1. **Root-list explanation:** full legal root move count predicts cost better than the ranked slate width.
2. **Recursive-branching explanation:** summed legal replies after each root move predicts cost better than root-only counts.
3. **Tile-composition explanation:** rack size, duplicate letters, and blanks affect cost beyond branch counts.
4. **Geometry explanation:** occupied-board count affects cost beyond rack size and root branching.

The primary mechanism hypothesis is that the one-ply recursive branching proxy (sum of opponent legal replies across all legal root plays) has higher rank association with native exact node count than ranked candidate slate width on the development corpus. This is exploratory and not a strength claim.

## Frozen data and measurements

- Use only M447's five-game **training** split, selecting every row that satisfies M447's already frozen public eligibility rule: bag empty, combined rack size <=6, candidate slate >=16.
- M447 validation was already opened by M448 and cannot be retuned or described as independent confirmation. No M447 or M417 test data may be opened.
- Reconstruct the exact opposing rack from the bag-empty unseen multiset. For each selected row, measure ranked slate width, full legal root move count, summed/min/max opponent reply counts after each legal root move, rack size, duplicate count, blank count, board tile count, and score spread.
- Run the unchanged native exact solver once per state. Record exact nodes, elapsed time, completion, and legal-move generation parity/status. Abort the analysis on an illegal state, failed solve, native/Python inconsistency, or 300-second total cap.
- Report descriptive Spearman rank correlations with exact node count and pairwise feature/node ordering. No significance test, threshold search, validation analysis, policy modification, or promotion.

## Falsification and interpretation

The primary hypothesis fails on this corpus if the reply-branching proxy's absolute Spearman correlation does not exceed that of slate width. If root move count wins but reply branching does not, recursive aggregation is not supported by this diagnostic. If none has a stable ordering in this small sample, conclude that this corpus is too small/narrow and design a legal adversarial state generator rather than tune a threshold. Exact node count is the primary cost measure; wall time is secondary and may include runtime noise.

## Reproduction

From `C:\GitHub\scrabble`:

```powershell
mitsake\.venv\Scripts\python.exe mitsake\scripts\m449_exact_complexity_discovery.py --preflight
mitsake\.venv\Scripts\python.exe mitsake\scripts\m449_exact_complexity_discovery.py
```

The run hashes the M447 training trace and audit before analysis and writes one fixed JSON result. Candidate defaults and the champion registry are untouched.

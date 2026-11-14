# M449 results: exact endgame complexity discovery

## Outcome

The corrected native diagnostic completed nine eligible M447 training states from five game seeds in 25.278 seconds. M447's audit and the training trace hashes matched the preregistration. No validation or test rows were read. Each position was solved exactly; native root move lists and native count-only reply enumeration were used. Terminal plays that emptied the rack were correctly assigned zero replies.

| Public descriptor | Spearman vs exact nodes |
|---|---:|
| Ranked candidate slate width | 0.353 |
| Full legal root move count | 0.500 |
| Sum of legal opponent replies over root plays | 0.650 |
| Opponent replies, maximum for a root play | 0.117 |
| Opponent replies, median root play | 0.033 |
| Combined rack tiles remaining | 0.685 |
| Duplicate-tile excess | 0.484 |
| Blank count | 0.621 |
| Board tile count | -0.685 |

The preregistered descriptive hypothesis passed: reply-count sum had greater absolute rank correlation with exact nodes than slate width. One position (seed 20267569, turn 40) had 556 root legal plays, reply sum 4,729, 229,303 exact nodes, and 6.170 seconds of oracle time. Another position had a higher reply sum (8,158) but only 19,945 nodes and 1.285 seconds. Thus the reply sum improves the slate descriptor in this small sample but does not explain search cost by itself. Rack size and board occupancy are also associated with cost, and tile identity, terminality, move ordering, alpha-beta cutoffs, and transpositions remain plausible contributors.

## Implementation correction and limits

The first prototype attempted to deep-copy full game objects for every root move and did not complete within the five-minute cap. That run produced no result and is classified as an implementation failure. The corrected implementation copies only the board, uses the already available native count-only move generator, and completed in 25.278 seconds. A terminal-move accounting correction was made before the final recorded run; the earlier uncorrected output was discarded.

This is a descriptive diagnostic, not a fitted predictor, significance test, strength result, or confirmation. Nine states from five games are highly clustered. The one-ply count is still costly to compute and misses substantial alpha-beta variability. No threshold or production behavior was changed. M431 remains opt-in/default-off.

## Reproduction

```powershell
cd C:\GitHub\scrabble
mitsake\.venv\Scripts\python.exe -m py_compile mitsake\scripts\m449_exact_complexity_discovery.py
mitsake\.venv\Scripts\python.exe mitsake\scripts\m449_exact_complexity_discovery.py --preflight
mitsake\.venv\Scripts\python.exe mitsake\scripts\m449_exact_complexity_discovery.py
```

The row-level artifact is `M-449_exact_complexity_discovery.json`. The source-only diagnostic does not modify engine defaults.

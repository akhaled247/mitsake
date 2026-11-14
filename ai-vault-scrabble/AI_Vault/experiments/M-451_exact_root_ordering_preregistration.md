# M451: Exact endgame root move-ordering sensitivity

## Observation and mechanism

M450 rejected one-ply branching sum as a general cost predictor. Exact nodes were weakly related to branch counts and varied sharply at similar widths. Source inspection found that Mitsake's exact solver starts each fresh root with zero history scores; `order_actions` therefore leaves root order to legal-move generator order. Alpha-beta node count depends on which root action establishes a strong bound first. Macondo's public endgame engineering notes describe iterative-deepening-derived move ordering and transposition guidance; a 2001 Lines of Action study reports search-cost gains from learned best-move ordering. These are mechanism leads, not Scrabble evidence.

Hypothesis: simple actor-aware root ordering will change exact node count materially while preserving exact utility and action optimality. Compare three distinct orderings: current generator/history baseline; immediate score favorable to the player to move first (high score first when maximizing, low score first when minimizing); and rack-out/tiles-played first, then actor-favorable score. Include actor-unfavorable score first as an inversion control. Root ordering changes only; internal history ordering, move set, transposition table, and score rules stay fixed.

## Frozen development data and outcomes

- Use the nine M447 **training** positions used by M449, whose exact baseline utilities/nodes are archived there. This is development data and is not held-out confirmation. Do not read M447 validation, M450 held-out analysis, or any test split for this experiment.
- For each position and ordering, run a fresh exact solve with a fresh transposition/history table. Record exact score, best action, nodes, wall time, and legal-return status.
- Correctness gate: every mode returns a legal action and the exact utility equals archived baseline on every row. A mismatch rejects the ordering implementation immediately.
- Primary mechanism metric: per-position node ratio to baseline and the median paired log node ratio per ordering. Report all rows and cost, no significance or strength claim. Treat an ordering as a useful stepping stone only if it preserves exact values and reduces nodes on at least six of nine states without a severe aggregate regression (geometric-mean node ratio <1.0).
- Total analysis cap 600 seconds. No parameter search, retries, opponent play, or production-default change.

## Falsification and next step

If modes preserve values but do not reduce nodes on at least six states, reject these simple root orderings and test iterative-deepening/PV ordering or position-conditioned search control. If a mode reduces nodes, preregister a fresh held-out position cohort before any broader speed/strength claim. M431 remains opt-in/default-off.

## Source transfer and provenance

- Kocsis, Uiterwijk & van den Herik (2001), *Move Ordering using Neural Networks*, DOI `10.1007/3-540-45517-5_6`: predicts likely-best moves to order alpha-beta in Lines of Action. Transfer is move ordering only; no model or code is copied.
- Del Solar (2023), *Exhaustively solving Scrabble endgames using chess programming techniques*: implementation notes from Macondo's author describe iterative deepening for ordering and report that simple killer ordering did not help; the same article discusses transposition move guidance. This is an author engineering report, not controlled independent evidence.
- Macondo is GPL-3.0. M451 uses only the public algorithmic idea and local Mitsake implementation; no Macondo source is copied.

## Reproduction

Build the native extension after the source freeze, run targeted compilation/parity smoke checks, and execute:

```powershell
cd C:\GitHub\scrabble
mitsake\.venv\Scripts\python.exe mitsake\scripts\m451_exact_root_ordering.py
```

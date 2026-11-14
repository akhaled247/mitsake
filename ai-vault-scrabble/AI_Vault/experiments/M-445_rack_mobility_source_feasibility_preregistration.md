# M-445: Rack-mobility source feasibility pilot

## Question and competing explanations

M439 showed that maximizing geometric frontier did not reliably create more exact-endgame high-branch states. M441–M444 suggest legal-move count after a candidate placement is a much closer measure of the next position's available play surface, but only on six synthetic fixtures.

- **Mechanism hypothesis:** selecting from the established equity/score candidate union by exact legal-move count on the resulting board and leave rack changes game trajectories and yields more naturally reachable high-branch endgames than score-greedy or static-equity self-play.
- **Adversarial alternative:** the count is board-dependent and may reward superficially wide but strategically weak positions; synthetic correlation may not generalize to full games.
- **Cost alternative:** exact counts may be too expensive across ordinary turns even without Python move-object conversion.
- **Scope:** source feasibility only. This cannot establish playing strength and cannot unlock any move-level endgame evaluation.

## Frozen treatment

Three deterministic self-play policies each play both seats on the same five fresh seeds: `greedy`, `equity`, and `mobility`.

The mobility controller enumerates all legal plays, builds the frozen M441-style slate with `_rank_search_candidates(..., candidates=12, candidate_pool="equity_score_union")`, and for every slate play computes the exact native legal-move count on the resulting board with the unrefilled leave rack. It chooses maximum count, then static equity, score, and stable move key. Greedy and static-equity controls retain their existing full-legal-list selection. Public candidate-slate eligibility is measured identically for every policy.

The new treatment therefore tests a concrete algorithmic source mechanism and its real-game computational cost. It does not change the engine or champion.

## Frozen evaluation

- Seeds: `20267530-20267534`, paired across all policies, training/source-feasibility data only.
- Primary public outcome: number of game groups with at least one decision where the bag is empty, combined rack size is at most six, and candidate slate size is at least 16.
- Report paired qualifying groups, eligible/high-branch rows, maximum slate, completed games, and wall time. Retain only public summary rows; no move identities, actions, candidate values, game scores/outcomes, or hidden-rack information.
- Exact thresholds, policy definitions, and source metric are fixed before collection. No validation/test analysis or M431 move evaluation.
- Per-policy hard wall cap: 1,800 seconds. Whole collection process-tree cap: 4,500 seconds. No retry or seed replacement; any failure retires the whole seed block.
- Audit checks trace hashes, policy/seed coverage, public count invariants, and paired comparisons. No significance claim is planned at five seeds.

## Predictions and falsification

Prediction: mobility completes within its cap and yields at least two qualifying groups, exceeding greedy by at least one paired group. This is a feasibility screen, not a confirmation threshold. Failure of the runtime cap falsifies practical feasibility for this all-turn policy as implemented. Completion without the yield pattern fails to support the source-generation mechanism on this pilot. A positive result only licenses a separately preregistered larger fresh replication; it does not license action/value inspection, a strength claim, or an M431 cohort.

## Reproduction

After freezing the collector, auditor, supervisor, and this preregistration:

```powershell
cd C:\GitHub\scrabble
mitsake\.venv\Scripts\python.exe mitsake\scripts\m445_generator_supervisor.py --preflight
mitsake\.venv\Scripts\python.exe mitsake\scripts\m445_generator_supervisor.py
mitsake\.venv\Scripts\python.exe mitsake\scripts\m445_generator_public_audit.py
```

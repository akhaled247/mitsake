# M447: Fresh high-branch public-state cohort under rack mobility

## Purpose

M446 confirmed that count-only rack mobility generates more high-branch bag-empty endgame groups than greedy and static-equity self-play. Collect fresh public states from this fixed mobility self-play policy to test the already opt-in M431 completed-root incumbent on an independent cohort. The source policy is frozen; this collection does not tune it or the M431 treatment.

## Frozen source policy

Both seats use M446's policy: enumerate legal plays; form the equity/score union slate with `_rank_search_candidates(candidates=12)`; choose from that slate by exact native legal-move count on the resulting board and leave rack, then static equity, score, and stable move key. NWL23 rules, blank handling, tie-breaking, and the count-only Rust extension are frozen. Any implementation/hash mismatch aborts before collection.

## Cohort and collection

- Five training games: seeds `20267565-20267569`.
- Fifteen validation games: seeds `20267570-20267584`, in three fixed five-game batches.
- One mobility-policy self-play game per seed. No retries or replacements; any batch or whole-run failure retires the entire block.
- Each batch cap: 3,600 seconds. Whole-run external process-tree cap: 14,400 seconds.
- Record every source decision as a minimal public state plus seed/turn/split and recomputed legal candidate-slate size. Do not persist selected actions, move identities, candidate scores/values, game scores/outcomes, or hidden/private fields.
- First run a hash/coverage/privacy/public-eligibility audit only. Do not run regret analysis until at least five validation game groups contain an eligible row.
- Eligibility is fixed: bag empty, own rack plus opponent rack size at most six, candidate slate at least 16. Include every row meeting the criterion; do not select on actions, scores, or solver outcomes.

## Split and use

Training rows are diagnostic only. Validation rows are the sole primary confirmation cohort. No test split or external strength panel is part of M447/M448. M431 remains disabled by default throughout.

## Reproduction

After freezing collector, public-only auditor, supervisor, preregistration, seed ledger, Python/Rust runtime, and lexicon:

```powershell
cd C:\GitHub\scrabble
mitsake\.venv\Scripts\python.exe mitsake\scripts\m447_generator_supervisor.py --preflight
mitsake\.venv\Scripts\python.exe mitsake\scripts\m447_generator_supervisor.py
mitsake\.venv\Scripts\python.exe mitsake\scripts\m447_generator_public_audit.py
```

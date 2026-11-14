# M457: Fresh-cohort coverage and bounded two-ply ordering replication

## Rationale and hypothesis

M456's preregistered public audit found only seven qualifying high-branch positions across four of ten games, so exact outcomes remain unopened. That is a sampling-feasibility failure, not evidence for or against the ordering mechanism. M457 uses a larger, entirely new cohort to test whether bounded-prefix two-ply ordering can reduce end-to-end exact-solve time when enough distinct game groups contribute positions.

Compare baseline mode 0, full two-ply mode 4, and bounded K=8/16/32 modes 5/6/7. Each bounded mode evaluates a prefix selected by actor-favorable immediate score, orders that prefix with two-ply minimax, appends every remaining legal action in baseline order, then runs the same complete exact search. No legal actions are pruned.

## Frozen cohort, procedure, and gates

- Reserve twenty fresh mobility-policy training games, seeds `20267645-20267664`, in four fixed five-game batches.
- Record public states and candidate-slate widths only. Do not inspect actions, regret, outcomes, private racks, or held-out test data during collection or public audit.
- Eligible rows: bag empty, combined rack size at most six, candidate slate at least sixteen.
- Open exact comparisons only if the privacy/integrity audit passes and at least eight distinct game groups contribute eligible rows.
- Analyze every eligible row in alternating arm order. Require each candidate to return a legal move with baseline-identical exact utility on every row.
- Per candidate primary development gate: geometric mean end-to-end wall-time ratio <=0.90, at least 60% of eligible game groups improve, and no group macro time ratio exceeds 2.0. Report node and runtime ratios by row and group. This is exploratory development evidence only; a pass requires a separately preregistered fresh held-out confirmation.
- Collection cap: 3,600 seconds per batch and 14,400 seconds total. Analysis cap: 1,800 seconds. No retries or replacements.

## Falsification and interpretation

If fewer than eight game groups qualify, classify M457 as another data-coverage failure; do not lower eligibility or reopen the gate. If coverage passes but no bounded K passes the frozen runtime gate, reject the current bounded-prefix ordering family as a practical runtime improvement. Exact utility or legality mismatch invalidates the candidate implementation. A passing K advances only to held-out confirmation; it is not promotion evidence.

M456 remains a closed public-coverage result. No production default, champion, scoring rule, or benchmark definition changes.

## Reproduction

Freeze this registration, seed ledger, collector, auditor, supervisor, analyzer, Rust/Python source, compiled extension, runtime, and NWL23 lexicon. Run the supervisor, audit public coverage, then run the frozen analyzer only when its coverage gate opens.

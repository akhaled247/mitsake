# M458: Bounded two-ply coverage replication after collector wiring repair

## Rationale and hypothesis

M456's public audit found seven qualifying high-branch positions across four of ten games, below its preregistered minimum; exact outcomes remain unopened. M457 then failed before collection because its copied supervisor still targeted the M456 collector, whose output guard refused existing files. The failed launch collected no M457 games, and its incomplete manifest and freeze are preserved. M458 fixes that collector path, uses fresh seeds, and adds a preflight assertion that the frozen supervisor targets the ID-matched worker.

Test whether bounded-prefix two-ply root ordering reduces end-to-end exact-solve time when adequate position and game-group coverage exists. Compare baseline mode 0, full two-ply mode 4, and bounded K=8/16/32 modes 5/6/7. Bounded modes score only the immediate-score-favorable prefix with two-ply minimax, append every remaining legal move in baseline order, and then run unchanged full exact search.

## Frozen cohort, procedure, and gates

- Reserve twenty fresh mobility-policy training games, seeds `20267665-20267684`, in four fixed five-game batches.
- Collect public states and candidate-slate widths only. Do not inspect actions, regret, outcomes, private racks, or held-out test data during collection or public audit.
- Eligible rows: bag empty, combined rack size at most six, candidate slate at least sixteen.
- Open exact comparisons only if privacy/integrity audit passes and at least eight distinct game groups contribute eligible rows.
- Analyze every eligible row in alternating arm order. Each candidate must return a legal move with baseline-identical exact utility on every row.
- Per-candidate development gate: geometric mean end-to-end wall-time ratio <=0.90, at least 60% of eligible game groups improve, and no group macro time ratio exceeds 2.0. Report per-row and per-group node/time ratios. Passing only warrants a separately preregistered fresh held-out confirmation.
- Collection cap: 3,600 seconds per batch and 14,400 seconds total. Analysis cap: 1,800 seconds. No retries or replacements.

## Falsification and interpretation

If fewer than eight groups qualify, classify M458 as a data-coverage failure without changing eligibility or opening exact outcomes. If coverage passes but no bounded K meets the runtime gate, reject this bounded-prefix family as a practical improvement. Any legality or exact-utility mismatch invalidates the implementation. No production default or champion changes.

## Reproduction

Freeze this registration, seed ledger, collector, auditor, supervisor, analyzer, Rust/Python sources, compiled extension, runtime, and NWL23 lexicon. Preflight must verify that the supervisor's `WORKER` is `m458_mobility_public_cohort.py` and that all M458 output paths are absent. Then collect, audit public coverage, and run exact analysis only after its gate opens.

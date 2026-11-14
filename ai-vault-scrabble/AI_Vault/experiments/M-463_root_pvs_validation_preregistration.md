# M463: Fresh validation of root-level PVS

## Hypothesis

M462's root-level principal-variation search passed its development screen with exact utility parity and lower end-to-end solve time. M463 tests whether this survives independent validation positions. Baseline mode 0 searches every root action with the standard alpha-beta window. PVS mode 13 searches the first baseline-ordered action with a full window, later actions with a one-point null window, and re-searches any candidate that improves the incumbent. Every legal root action remains covered.

## Frozen cohort and procedure

- Collect twenty fresh mobility-policy validation games on seeds `20267685-20267704`, in four fixed five-game batches.
- Public-state collection only. Do not inspect actions, regret, outcomes, or hidden/private racks before the audit.
- Eligible positions: bag empty, combined rack size <=6, candidate slate >=16.
- Exact comparison opens only if the public audit passes and at least eight distinct validation game groups contribute eligible rows.
- Compare modes 0 and 13 on every eligible row, alternating order. Use fresh solver state per arm.
- Correctness gate: every move is legal and exact utility equals baseline for every row.
- Primary validation gate: geometric mean wall ratio <=0.90, at least 60% of eligible game groups faster, and worst group macro ratio <=2.0. Report node ratios and uncertainty by game group. A pass supports a separate fair-budget game-strength evaluation; it does not itself justify a default change.
- Collection cap 3,600 seconds per batch / 14,400 seconds total; analysis cap 1,200 seconds. No retries or seed replacement.

## Falsification

Insufficient eligible groups closes the comparison without threshold changes. Exact/legal mismatch invalidates implementation. Failure of any primary criterion means the M462 timing gain did not confirm; no promotion/default change and no retuning on this validation set.

## Reproduction

Freeze this preregistration, seed ledger, collector, auditor, supervisor, analyzer, source/runtime, extension, and NWL23 before collection. Supervisor preflight must verify its worker is `m463_mobility_public_cohort.py`. Collect, audit public coverage, and analyze only after the validation gate opens.

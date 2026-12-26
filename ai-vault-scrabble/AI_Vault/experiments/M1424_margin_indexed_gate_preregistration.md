# M1424 preregistration — margin-indexed paired action value

## Hypothesis

M1380 trained one binary/ternary terminal match-point delta per root. M1423 established that, under its frozen static suffix, shifting only starting score preserves action sequence and terminal residual margin. A fixed small model can use the resulting correlated hypothetical-margin labels to gate the M1379 teacher action more selectively at the actual score margin.

## Fixed fit

Development data are the already exposed 1,344 M1379 paired roots and their one paired static-continuation terminal world. Reconstruct every public root and both locked actions; require hash/action parity. For each branch, residual margin is terminal actor-relative spread minus original root margin. Generate labels at hypothetical margins -300 through +300 in steps of 30, using the exact integer W/D/L match-point function. These 21 labels are correlated views of one root/world, not independent samples; each root has total weight one.

Use the existing 10 antisymmetric action-difference features crossed with the nine fixed M1380 state contexts. Replace only the margin context with the hypothetical margin. Fit one no-intercept ridge model with lambda=1.0 and training RMS feature scaling. No sweep, threshold tuning, or post-fit selection. At inference, gate the teacher action iff predicted candidate-minus-static match-point delta is strictly positive; ties preserve static rank one.

The M1380 historical source freeze differs from the current shared tree only in `native_bridge.py` (the later M1420 edit). M1424 freezes the current bridge. Before fitting, replay all 1,344 M1379 training roots and require exact root hashes and both action IDs; any parity failure stops the route. All other M1380 frozen inputs and the M1373 teacher/model hashes must match their recorded freeze.

## Fresh comparison

Excluded activation smoke: seed 142499999. Outcome-blind pilot: 24 roots, seeds 142400001–142400024. Pilot requires all 24 roots, at least two changed choices, legal actions, p95 decision time <=2,000 ms, and max <=2,050 ms. Lock pilot actions before paired terminal continuations; pilot outcomes do not enter the main estimate.

If pilot passes, evaluate 1,344 independent fresh roots, seeds 142401001–142402344. Generate and persist all action locks before opening terminal outcomes. Compare static rank one vs margin-gated teacher on the identical physical hidden deal and identical continuation RNG, using the frozen M1379 static-equity suffix. Audit root/action uniqueness, zero overlap with M1379 training roots, and zero public-board overlap with M1373 training/validation/heldout boards. Preserve durable per-root progress; unresolved/error rows are not success.

Primary is paired match-point delta, with 20,000 seed-cluster bootstrap replicates and fixed bootstrap seed 142490001. Advance only if the gate changes >=5% of actions, mean match-point gain >=+0.02/root, and the 95% bootstrap lower bound is >0. Report W/D/L transitions, spread, decision and game-total chooser time, and all-root results. A pass permits only a separate serious-opponent registration; no default change or strength claim follows this local static-suffix screen.

## Integrity and scope

No official match seeds. M1379/M1380 exposed records are development-only. Synthetic margin labels are never counted as independent games. Freeze sources/data/model before smoke; no hidden rack or refill assignment is serialized. If the invariance smoke, fit parity, pilot, or integrity audit fails, close without interpreting strength.

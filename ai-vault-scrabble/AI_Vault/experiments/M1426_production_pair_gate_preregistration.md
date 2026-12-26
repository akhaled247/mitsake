# M1426 preregistration — production-pair-specific margin gate

## Hypothesis

M1425's M1424 gate failed when transferred from static-rank-one/teacher pairs to production-SearchAgent/teacher pairs. A single fixed margin-indexed fit on complete production-pair outcomes may correct that distribution shift and recover match points from the teacher alternative.

## Training data and fixed model

Use the 1,344 already completed M1425 development roots only. Reconstruct each M1425 production action and M1373 teacher action and require exact root/action parity. Production terminal spreads come from M1425; for roots where M1425 selected the teacher, reuse that paired teacher spread. For other roots, evaluate the locked teacher action on the same deterministic M1425 root and continuation RNG. No M1425 main outcome is used as evaluation.

Build the existing 90 antisymmetric M1380 action-difference/state-context features for production-vs-teacher. For each action pair, derive residual terminal margins and generate correlated W/D/L delta labels over -300..+300 by 30, as M1424. Weight each original root total one. Fit one no-intercept ridge model, lambda=1.0, with training RMS scaling and no sweep. At inference use actual root margin and select teacher iff predicted candidate-minus-production MP delta >0; ties preserve production.

## Fresh transfer comparison

Excluded smoke: seed 142699999. Pilot: 24 fresh roots, seeds 142600001–142600024; require >=2 changes and combined chooser p95/max <=2,000/2,050 ms. Lock actions before paired static-suffix outcomes; pilot results are descriptive only.

Main: 1,344 fresh roots, seeds 142601001–142602344. Lock all production/teacher/gate actions before terminal outcomes. Compare selected vs production on identical physical deals and continuation RNG, with frozen M1379 static-equity suffixes. Audit zero M1425 training-root overlap, zero M1379 training-root overlap, and zero public-board overlap with M1373 train/validation/heldout. Keep all per-root outcomes and action locks durable; do not serialize hidden racks/refill assignments.

Primary is selected-minus-production paired MP/root with 20,000 seed-cluster bootstrap replicates and seed 142690001. Advance only if action changes >=5%, mean MP gain >=+0.02/root, 95% CI lower >0, no illegal actions, and no chooser call exceeds 2,050 ms. Report W/D/L, spread, actual chooser and game-total times, and unsupported exchange/pass feature fallbacks. A pass permits a separate serious-opponent comparison only; no default promotion from this screen.

## Integrity

Run with `mitsake/.venv/Scripts/python.exe`. No official match seeds. M1425 data are development-only. Any root/action parity, candidate-features, source-freeze, clock, or overlap failure stops the route without strength inference.

# M667 prototype and data-independent feasibility checkpoint

**Date:** 2026-11-16. No M667 data, labels, or seeds have been opened or reserved.

## Prototype

Added `mitsake/scrabble_engine/bayesian_action_mixture.py`, an isolated pure-Python experiment primitive. It computes M640-style action likelihoods over a fixed gamma grid, scores each observed action with the pre-action Bayesian mixture, then updates normalized log weights. `prequential_log_scores` resets to a uniform prior for each call/game. It is not wired into `SearchAgent` or production defaults.

Focused properties verified:

- first-action score equals the uniform-prior mixture, before observing that action;
- sequential scores equal the finite Bayesian marginal likelihood;
- independent calls reset the game prior;
- a concentrated posterior matches its selected fixed model;
- M640's utility scaling and action-grid validation are correct.

Command: `cd mitsake; .\.venv\Scripts\python.exe -m pytest tests/test_bayesian_action_mixture.py tests/test_m666_analyze.py --tb=line --override-ini addopts= -q` — **8 passed**. The M666 analyzer tests are included as an unrelated check of the immediately prior experiment's test artifacts; no M666 panel values were read.

## Data-independent support/runtime audit

M641's frozen independent 80-game, 16-ply collection completed in **1,437.28 seconds**, with **587 eligible Macondo choices across 80 game groups** and replay/rack-integrity pass. M640's collector explicitly captures `acting_rack_before` for Macondo only; its scorer verifies that every observed move uniquely matches the complete legal set and checks tile/rack conservation, while rejecting any Mitsake-rack leak. These existing artifacts establish the data path and source pattern; no M641 values were reused to fit M667.

For M667's 40-game held-out split, proportional support projection is about **293 eligible choices**, above the frozen 250-action floor, with expected coverage in 40 distinct games above the 30-game floor. This projection is uncertain because eligibility varies with game trajectory; the preregistered one-attempt stop remains in force if observed support is below floor. A 40-development/40-held-out collection at M641's observed throughput projects to roughly **1,438 seconds**, below M667's 3,600-second cap. These are feasibility projections, not M667 results.

## Next

Audit the exact M640 parser/scorer and source/runtime freeze inputs; add an M667 end-to-end fixture for online weight reset/label timing. Then write the 80-seed reservation and freeze all inputs before collecting. No strategic, rack-inference, or strength conclusion follows from the prototype or prior-art feasibility projection.

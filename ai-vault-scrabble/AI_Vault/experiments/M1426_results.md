# M1426 results — production-pair-specific margin gate

**Disposition: rejected; no production change.** Recovered complete paired training labels on all 1,344 M1425 development roots. The 436 M1425-selected teacher branches were reused; 380 missing teacher branches were replayed on the same root and continuation RNG. No unsupported production actions occurred. The fixed fit used 28,224 correlated margin labels, one total weight per original root; descriptive training RMSE was 0.2457.

The 24-root fresh pilot changed 10 choices, combined decision p95/max 274.5/414.9 ms, and descriptive MP delta -0.0833. Its outcomes were excluded from the main estimate.

On 1,344 fresh production roots, the production-pair-specific gate changed 431 choices (32.07%). Selected vs production W-D-L was 776-7-561 vs 781-8-555. Paired MP delta was -0.004092/root (20,000-cluster-bootstrap 95% CI [-0.018601,+0.010789]); mean spread delta -0.562. Combined decision p95/max was 279.78/606.38 ms. Mean game-total chooser time was 276.47 ms selected vs 200.34 ms production. Zero overlap with M1425 training roots, M1379 training roots, or 242,236 M1373 train/validation/heldout boards. The CI upper bound is below the preregistered +0.02 advance requirement; the route is rejected.

M1424's static-rank-one gain did not transfer to production (M1425), and direct production-pair retraining did not recover it (M1426). Stop this margin-gate line. No serious-opponent registration, integration, or strength claim follows.

Artifacts: `M1426_model.json`, `M1426_training_progress.jsonl`, `M1426_main_actions_locked.json`, `M1426_main_progress.jsonl`, `M1426_results.json`, pilot/smoke, source freeze, and preregistration. Runner: `mitsake/scripts/m1426_production_pair_gate.py`.

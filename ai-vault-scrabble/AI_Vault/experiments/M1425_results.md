# M1425 results — margin-gate transfer to production

**Disposition: transfer rejected; no production change.** The system-Python smoke failed against an older installed extension; the repository `.venv` smoke passed. Freeze v3 pinned the venv interpreter/native extension before pilot. The 24-root pilot changed 6 choices, decision p95/max 266.7/356.5 ms, and descriptive paired MP delta 0.0.

On 1,344 independent fresh roots, the frozen M1424 gate changed 436 production choices (32.44%). Selected vs production W-D-L was 750-4-590 vs 759-6-579. Paired MP delta was -0.007440/root (20,000-cluster-bootstrap 95% CI [-0.024182,+0.008929]); mean spread delta -1.5625. Combined decision p95/max was 286.59/679.81 ms. Mean game-total chooser time was 278.43 ms selected vs 200.37 ms production. Root overlap with M1379 training and public-board overlap with all 242,236 M1373 train/validation/heldout boards were zero. The registered gate failed its MP and CI requirements.

The M1424 model's positive static-rank-one comparison did not transfer to actual SearchAgent-vs-teacher pairs. No integration, serious-opponent registration, or strength claim follows. A production-pair-specific fit would require complete independent teacher-branch labels on the M1425 development roots and a new fresh confirmation; do not reuse the failed M1424 coefficients.

Artifacts: `M1425_main_actions_locked.json`, `M1425_main_progress.jsonl`, `M1425_results.json`, pilot/smoke artifacts, source freezes v1–v3 and protocol amendments 01–02. Runner: `mitsake/scripts/m1425_production_transfer.py`.

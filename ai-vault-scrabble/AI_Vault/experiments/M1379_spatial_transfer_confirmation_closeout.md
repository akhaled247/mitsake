# M1379 closeout — frozen WDL transfer not independently confirmed

## Result

The outcome-blind pilot passed (24/24 eligible, 13 changed actions, p95 133.1 ms). The fresh confirmation completed all 1,344 registered seed clusters with 754 changed actions (56.1%) and no errors. The frozen M1373 model hash matched exactly.

Terminal outcomes: baseline 759-8-577 W-D-L; candidate 759-10-575. Candidate-minus-baseline mean match points were +0.000744/root; 95% seed-cluster bootstrap CI [-0.01972,+0.02158]. Mean spread delta was -0.411/root (95% CI [-142.125,+131.275]). The upper match-point bound is below the unchanged +0.05/root adoption threshold; this independently rejects the frozen model transfer for this policy/continuation setup despite changing over half the actions.

Across the 754 changed roots, the model moved 99 losses to wins and 97 wins to losses, plus two losses to draws, two wins to draws, and two draws to losses. The large action-change rate therefore reflects nearly balanced outcome reversals, not a weak activation screen.

Root decision latency p50/p95/p99/max was 74.73/135.91/152.28/245.30 ms. In the one-root policy-substitution games with static continuations, measured chooser totals averaged 145.6 ms baseline and 217.4 ms candidate (p95 222.1/319.2 ms). Total run wall was 368.8 seconds. These local continuation results are not a Macondo strength claim. No production source, model, or default changed.

Integrity checks: all 1,344 public root hashes were unique; exact overlap with reconstructed M1375 evaluation roots was 0/96; public board overlap with M1373 train/validation/heldout states was 0 across 242,236 distinct boards. Every seed cluster completed and 1,344 durable progress rows were written. No official benchmark seeds were used.

## Evidence

`M1379_spatial_transfer_confirmation_preregistration.md`, `M1379_source_freeze.json`, `M1379_smoke.json`, `M1379_pilot.json`, `M1379_results_actions_locked.json`, `M1379_results_progress.jsonl`, `M1379_results.json`, `M1379_main.stderr.log`, `M1379_run.ps1`, and `mitsake/scripts/m1379_spatial_transfer_confirmation.py`.

# Session 256 - M545 fresh posterior diagnostic

M544 collected 5 fresh games (seeds 20269703-20269707), 120 exact-replayed turns. M545 preregistered first eligible public state per game and used the context-bound RangeFinder variant, budget10/cap3s. All five exact parity and inference attempts passed; no helper process timeouts. True-leave LiftBits were +0.214, +0.657, +0.289, +2.035, +0.460: 5/5 positive, median +0.460. Inference ran 4-7/10 mini-sims. All contexts expired; 2/5 walls <=3.5s. Fresh small-sample mechanism evidence only; no action-quality or strength claim. Freeze hashes all match.

Next M546: independently collect seeds 20269708-20269717 (10 games) using same M530 public-history settings and exact helper; preregister/freeze before collection and verify fail-fast. Then apply the identical M545 selector/inference protocol. This tests replication, not promotion. If replicated, design paired action-value/strength test under equal compute. No defaults/champion changes.

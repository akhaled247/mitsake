# M1145 actual-rack bingo blocking diagnostic

**Decision: CANDIDATE SIGNAL ONLY; NO ENGINE CHANGE.** Across the 80 audited M1126 depth-2 games, 161 legal Quackle bingos immediately followed a Mitsake play. In 95/161 contexts (59.0%), at least one legal Mitsake alternative scoring no more than five points below the recorded move made Quackle's exact subsequently played bingo illegal. All 161 recorded actions and observed bingos passed replay legality checks.

The affordable-blocker rate was 59/95 (62.1%) in Mitsake losses and 36/66 (54.5%) in wins. The loss-minus-win difference was +7.6 percentage points, with a cluster bootstrap 95% interval [-7.8,+23.2] points. Blocker score costs varied widely; the median was zero in both result groups. This weak, noisy outcome association does not show that a blocking move would have won or that the engine could have predicted the hidden rack.

The next registered diagnostic samples opponent racks from each public unseen inventory to test whether board bingo exposure is predictable without the revealed rack. It uses a separate common-world screen and does not treat exact hindsight blockers as deployable policy.

Artifacts: `M1145_actual_bingo_blocking_preregistration.md`, `M1145_actual_bingo_blocking_diagnostic.py`, fixtures, progress and results JSON.

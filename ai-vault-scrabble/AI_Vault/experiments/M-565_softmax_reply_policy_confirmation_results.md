# M565 results: prospective softmax reply-policy confirmation

**Status:** Fixed leave-aware choice model confirmed for action prediction; no playing-strength inference.

## Cohort and integrity

All 20 fresh seeds (20269798-20269817) completed against the pinned Macondo v0.13.9 SIMMING_BOT at a 12-second action context. The turn stream contains 254 Macondo replies: 237 plays and 17 exchanges. Every Macondo reply carried its actual rack, no Mitsake turn carried a rack field, all 237 plays uniquely replayed from board transitions and racks, and all 254 transitions passed tile conservation. Fourteen terminal playout word scores were separated from settlement. All 28 pre-run hashes matched; the panel opponent-version label matches the pinned v0.13.9 build.

## Registered primary result

The fixed treatment `softmax(static_equity / 4)` improved observed-play log likelihood over the fixed score-only control `softmax(score / 8)` by **+0.483 nats per play**. The equal-game-weighted game-cluster bootstrap 95% interval was **[+0.301, +0.655]**. The registered support rule (lower bound >+0.05 nats/play) passed. The treatment had positive mean log-likelihood gain in **17 of 20** game clusters.

Descriptively, median immediate-score regret was 9 points; mean was 13.78. This contextualizes the action model only and is not a move-strength result.

## Interpretation and limits

M564's exploratory signal generalized to a fresh cohort with fixed parameters. The result supports a calibrated static-equity softmax as a probabilistic model of Macondo's move choices at this version and 12-second budget. It does not establish that the resulting hidden-rack posterior is better calibrated, that Mitsake's own decisions improve, or that playing strength increases.

The existing rack-posterior path uses a normalized static-equity softmax at temperature 3.0 with a bounded particle budget. M566 tests whether changing that likelihood temperature to 4.0 improves hidden-rack composition Brier score on independently collected histories. No production default, champion, or EX-182 promotion change follows from M565.

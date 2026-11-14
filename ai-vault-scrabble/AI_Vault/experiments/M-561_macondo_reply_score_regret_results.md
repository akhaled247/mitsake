# M561 results: Macondo reply score-regret audit

**Status:** Registered material-mismatch rule supported; exploratory diagnostic only.

## Question and frozen criteria

M561 tested whether the max-score reply proxy's move disagreement with Macondo reflects a meaningful immediate-score gap when the true rack is known. The registered adequate-proxy rule required median regret <=3 and the upper game-cluster 95% bound for regret >=15 below 25%. The alternative material-mismatch rule required median regret >=5 and the lower bound for regret >=15 above 25%.

## Result

The complete-prefix cohort contains 17 games and 215 Macondo replies (200 plays and 15 exchanges). Median immediate-score regret was **9 points**; mean was **13.33**. **36.3%** of replies were at least 15 points below the legal true-rack maximum, with game-cluster 95% CI **[26.7%, 45.7%]**. The registered material-mismatch rule is supported; the adequate-proxy rule fails. The secondary exact max-score action match rate was 24.5% among plays.

By phase, median regret was 11 opening, 11 middle, and 6 late; the >=15-point fraction was 39.6%, 40.6%, and 24.0%, respectively. These are descriptive only.

The preregistered static-equity rank descriptor places the actual reply at a median 98.3rd percentile (mean 89.1%; 81.4% of replies at or above the 90th percentile). Median best-minus-actual static equity was 8.38. This suggests Macondo often accepts lower immediate score while retaining a high-ranked leave/equity move under Mitsake's evaluator. It does not establish that static equity is a better opponent model; that requires an independent confirmation cohort.

## Integrity and deviations

The pinned Macondo helper exceeded its frozen six-second context and panicked on seed 20269755 in late endgame. The partial game was excluded in full; no replacement was used. The preregistered minimum of 15 complete games and 200 replies was met.

The first analyzer attempt stopped on turn 3 before producing metrics because the recorded move string did not replay. An integrity-only audit established that the telemetry string does not reliably encode some applied board-spanning plays, while each of the 200 play transitions uniquely identifies one legal move from its exact board delta and captured rack. Ten event score deltas include terminal playout rack settlement; the other 190 equal the replayed word score. Fifteen exchange transitions passed rack/bag/board checks. A frozen analysis amendment therefore recovers applied actions from board transitions, uses the replayed word score, and separates terminal settlement. All 215 reply transitions passed tile conservation; all 200 plays replayed uniquely; no outcome metric had been computed before the amendment freeze.

The collection is partial but meets the frozen minimum. The measurement is an immediate-score proxy audit against one Macondo policy, not a game-strength comparison, opponent optimality claim, or promotion result. Keep EX-182, champion records, and production defaults unchanged.

## Reproduction

From the repository root, with `SCRABBLE_ENGINE=rust`:

```powershell
.\mitsake\.venv\Scripts\python.exe mitsake/scripts/m561_macondo_reply_score_regret.py
```

See `M-561_analysis_amendment2.md`, `M-561_analysis_amendment2_freeze.json`, `M-561_macondo_reply_score_regret_results.json`, and `M-561_collection_integrity.json` for the frozen analysis rule, hashes, row-level observations, and collection disposition.

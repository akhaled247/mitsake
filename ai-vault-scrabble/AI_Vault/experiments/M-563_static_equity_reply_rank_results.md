# M563 results: static-equity versus score rank

**Status:** Small positive rank shift observed; registered material-support gate not met. Opponent-policy diagnostic only.

## Cohort and integrity

All 20 fresh games completed against the pinned Macondo v0.13.9 SIMMING_BOT with a 12-second action context. The 503-turn stream contains 255 Macondo replies: 239 plays and 16 exchanges. True racks were present on every Macondo reply and absent from Mitsake turns. All 239 applied plays uniquely replayed as legal from board transitions and racks; all 255 transitions passed tile conservation. Seventeen terminal playout word scores were separated from settlement. All 27 pre-run implementation/helper/data hashes matched.

The panel JSON carried a stale generic `v0.13.8` opponent label. Before rank analysis, the collection amendment recorded that the invocation used the frozen `.tools/macondo-v0.13.9` executable and helper, the executable reports `v0.13.9`, and all pinned hashes match. No rows were changed or excluded for that label. The analysis used the turn stream only; the panel game-score summary was not used.

## Registered primary result

Across 239 plays, the game-weighted mean of `static-equity percentile - immediate-score percentile` was **+0.0463**. The game-cluster bootstrap 95% interval was **[+0.0321, +0.0620]**. The estimate is positive, but its lower bound does not exceed the preregistered +0.05 material-support margin. The falsification rule also did not trigger because the interval is above zero. Therefore the registered outcome is **inconclusive on the material-support criterion**, with a small positive directional shift.

Actual plays had mean score rank 0.902 (median 0.984) and mean static-equity rank 0.950 (median 0.991). Median immediate-score regret was 8 points (mean 12.56). The high score ranks show that Macondo frequently selects a high-scoring move even where it trails the score maximum; static equity provides only a modest additional rank fit in this cohort.

## Interpretation and limits

M561's material score-gap result did not translate into a large advantage for static equity on the registered action-rank scale. This does not establish that max-score is strategically accurate, nor that static equity improves action prediction enough to replace it. M562's six-second cohort is infeasible and is not pooled. M563 applies only to the pinned 12-second Macondo configuration. No strength claim, production change, champion change, or promotion inference follows.

Reproduce with `SCRABBLE_ENGINE=rust`:

```powershell
.\mitsake\.venv\Scripts\python.exe mitsake/scripts/m563_static_equity_reply_rank.py
```

See the preregistration, implementation and analysis freezes, metadata amendment, integrity manifest, and row-level JSON for provenance.

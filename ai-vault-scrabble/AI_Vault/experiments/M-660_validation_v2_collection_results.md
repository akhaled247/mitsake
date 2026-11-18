# M660 fresh validation collection v2 - result

**Disposition:** collection integrity PASS only; no outcome or action-label analysis.

The frozen collector ran pinned Macondo v0.13.8 commit `d69baf9821d3a954c6da968e5daca20d8e20f07d` for 300 deterministic NWL23 HASTY_BOT-vs-HASTY_BOT games on fresh validation seeds 20293828-20294127. It acknowledged autoplay, exited 0, and the frozen ID/header-only validator confirmed exact unique coverage: 300 game IDs and 6,926 turn rows. Elapsed time was 0.642s; `outcomes_read=false`. The full seed block is retired after this one collection attempt.

- Game log SHA256: `c89308b1517ab5350313d817dd0bc81eb328000fb7e0e614e5e3f256c0508a6`
- Turn log SHA256: `a90cb19a68f89a17899ecc58782430c4038102200447ff81e73bd06ea9c0dbf9`
- Precollection freeze SHA256: `b2232c212b04a7564ac3189b622ec735ed6d7c8091d58277dcca358e54da09d9`

The replacement block is selected prospectively because the previous validation block was retired after one root/action correctness smoke. This run reads only IDs, headers and row counts. It is not action-prediction or playing-strength evidence. The old test block 20293528-20293827 remains sealed and untouched. See `M-660_fresh_validation_split_amendment.md`, the v2 implementation freeze, raw logs, and `collection_result.json`.

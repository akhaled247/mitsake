# M588 results: immediate-score support breadth

**Disposition:** Full timing, input, legality, score-replay, and rack-conservation gates passed. This is a Macondo action-support diagnostic only.

## Integrity and replay

All 40 fresh games on seeds 20270138–20270177 completed in 1,920.29 seconds. The stream has 987 contiguous turn rows, zero truncations/helper failures, zero >1,200 ms decisions across 488 Mitsake choices (maximum 861.360 ms), and 50/50 frozen hashes. Cooperative movegen interrupted 344 times. The frozen analyzer replayed 467 valid Macondo plays across all 40 games; it excluded 32 exchanges and separated 31 terminal settlements. Legal move/score reconstruction and rack conservation passed. Turn-stream SHA-256: `7f8045820dbae637f27d6d23de5e6e102342245f3181fa04acfe82da0e113b52`.

## Registered support result

The mean game-equal action-coverage increment of E4+S8 over E4+S4 was **+0.04052**. The 20,000-replicate game-cluster bootstrap 95% interval was **[+0.02618, +0.05484]**, clearing the preregistered +0.02 lower-bound gate. The positive-increment falsification condition was not met.

Descriptively, action coverage increased from 59.31% to 63.38%, and all-legal equity-softmax mass captured increased from 64.03% to 67.73%. The deduplicated E4+S8 set averaged 9.29 moves and never exceeded the 12-move ceiling. Its conditional expected equity was 43.24 versus 43.65 for E4+S4, and conditional expected score was 39.41 versus 39.60. These are coverage-set descriptions, not move-value or strength estimates.

## Interpretation

The added score-ranked moves materially increase coverage of this pinned opponent's observed actions on the M588 distribution. They also lower the average static-equity and score values inside the expanded support, which shows the expected coverage-versus-quality tension. This result supports testing an E4+S8 root shortlist with selective compute allocation; it does not justify treating all twelve candidates equally or claim that Mitsake's playing strength improves.

Macondo's official overview describes exhaustive GADDAG move generation followed by equity sorting and deeper simulation for its elite bot. This result is therefore about a chosen move policy's support, not about Macondo's internal candidate probabilities. No Macondo code was copied; see [the technical overview](https://domino14.github.io/macondo/howitworks.html) and the pinned [v0.13.9 release](https://github.com/domino14/macondo/releases).

## Reproduction

- Preregistration: `M-588_score_support_breadth_preregistration.md`.
- Panel and analysis freezes: `M-588_implementation_freeze.json`, `M-588_analysis_freeze.json`.
- Panel integrity: `M-588_preanalysis_integrity.json`.
- Frozen analyzer/output: `mitsake/scripts/m588_score_support_breadth.py`, `M-588_equity_score_union_reply_support_results.json`.
- Panel, turn stream, and log: `M-588_panel.json`, `M-588_panel.jsonl`, `M-588_panel.log`.

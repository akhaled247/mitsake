# M587 results: equity/score union action support

**Disposition:** Full integrity and replay gates passed. The result is an opponent-policy support diagnostic only; it is not a playing-strength result.

## Integrity and replay

All 40 fresh games on seeds 20270098–20270137 completed in 1,961.47 seconds. The panel had 998 contiguous turn rows, zero truncations/helper failures, zero Mitsake decisions above 1,200 ms across 495 decisions, and 46/46 frozen input hashes. The maximum Mitsake decision was 867.744 ms. Cooperative movegen interrupted 329 times. Exact replay, legal move/score reconstruction, rack conservation, 480 eligible Macondo plays, and all 40 game contributions passed in the frozen analyzer. The turn stream SHA-256 is `ca4e5e286d89dd65bf4cfe0223aa089540bc9cd7b03a5809be2c1ce1f566ff3e`.

## Registered support result

The mean game-equal action-coverage gain of the deduplicated union of equity top four and score top four over equity top four was **+0.04979**. The 20,000-replicate game-cluster bootstrap 95% interval was **[+0.02896, +0.07276]**. The interval excludes zero, but its lower bound does not exceed the preregistered +0.05 advancement threshold. The material-gain gate therefore remains **inconclusive**; neither advancement nor the registered falsification condition was met.

Across eligible plays, descriptive action coverage was 54.38% for equity top four and 59.58% for the union. Mean all-legal equity-softmax mass captured was 63.63% and 66.23%, respectively. These descriptive figures do not establish that covered actions are strategically better.

## Interpretation

The data support a positive action-coverage difference for this pinned Macondo policy and M587 game distribution, with uncertainty that does not establish the preregistered minimum +5 percentage-point improvement. The result motivates further discovery of how support breadth trades off with coverage and search cost. It does not show an improvement in Mitsake's playing strength. Cooperative movegen remains opt-in; no default, champion, or EX-182 change follows.

## External source note

Macondo's official technical overview describes exhaustive move generation followed by equity sorting, using GADDAG, and notes that deeper simulation is used for its elite bot. The pinned v0.13.9 release is identified by signed commit `8a2a24b`. Thus this experiment measures empirical action support for a simming opponent; static-equity softmax is only the registered diagnostic reference distribution, not a claim about Macondo's internal move probabilities. No source code was copied. See [Macondo's search and move-generation overview](https://domino14.github.io/macondo/howitworks.html) and [the v0.13.9 release](https://github.com/domino14/macondo/releases).

## Reproduction

- Preregistration: `M-587_equity_score_union_reply_support_cooperative_preregistration.md`.
- Frozen panel and analysis inputs: `M-587_implementation_freeze.json`, `M-587_analysis_freeze.json`.
- Panel integrity: `M-587_preanalysis_integrity.json`.
- Frozen analyzer and output: `mitsake/scripts/m587_equity_score_union_reply_support.py`, `M-587_equity_score_union_reply_support_results.json`.
- Panel, turn stream, and log: `M-587_panel.json`, `M-587_panel.jsonl`, `M-587_panel.log`.

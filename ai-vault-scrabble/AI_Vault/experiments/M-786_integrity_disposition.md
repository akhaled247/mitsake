# M786 disposition: frozen arm watchdog stopped both panels

**Status:** stopped at the first cluster integrity failure; no complete games panel, no aggregate, no strength inference.

The exact zero-game preflight passed, including explicit construction of both clock policies with cooperative movegen enabled. The collector dispatched fresh seed 20297441 once. Both arms reached their frozen 900-second outer watchdog with incomplete two-game panels and no completed panel report. Each arm emitted 29 turn rows (21 in game 0 and 8 in game 1) and 14 complete direct Macondo helper records. The control helper CPU was 858.594 seconds; treatment helper CPU was 843.250 seconds. No helper timed out, and direct helper coverage was complete. The paired initial-state fingerprints matched. The sole stop cause was the registered arm watchdog and resulting incomplete panels.

This is an operational-budget failure, not a strength outcome or falsification of the time-bank hypothesis. The collector stopped after this cluster; 20297442-20297445 were uninvoked. Under the no-retry rule, retire the entire 20297441-20297445 block. Do not aggregate or use the partial trajectories as competitive outcomes.

M787 preregisters the same treatment, comparator, metrics and strength/resource gates on fresh seeds 20297446-20297450. Based on observed one-thread helper throughput, it prospectively raises the arm watchdog to 1,800 seconds and cluster bound to 3,700 seconds, retaining the eight-hour total cap. No thresholds or outcome criteria changed. The focused config regression remains passed; M787's exact preflight must pass before collection.

Artifacts: `M-786_source_freeze.json`, `M-786_collection_progress.jsonl`, `M-786_startup_logs/`, and partial `M-786_data/20297441/`. No aggregate is permitted. Champion and production defaults remain unchanged.

# M785 disposition: startup configuration rejected before game play

**Status:** stopped at first integrity failure; no competitive outcomes; no aggregate; no hypothesis update.

The frozen collector passed its zero-game preflight and dispatched seed 20297436 once. Both panel children exited during `SearchAgent` construction, before a Macondo helper call, game turn, or game outcome. The captured exception was `ValueError: move_stability and game_time_bank require the serial 12x64, 6000 ms spread court`. The explicit `search_cooperative_movegen_deadline=True` option was rejected by a constructor guard, despite the registered package requiring it and the policies enabling it by default. The collector correctly stopped after the first cluster and recorded seeds 20297437-20297440 as uninvoked.

The cause is an implementation/configuration validation defect. It is not evidence for or against the game-time-bank strength hypothesis. There are no competitive data to analyze. The complete 20297436-20297440 block is retired under the no-retry rule; no replacement seed is drawn within M785.

The guard was corrected to permit the preregistered cooperative movegen option and a focused regression test was added. That test passes. A new fresh-seed replication, M786, retains the same treatment, control, analysis and advancement gates and uses 20297441-20297445. Its preflight explicitly constructs both policies with cooperative movegen enabled. M785 binaries, source freeze, startup logs and failed cluster artifacts are preserved unchanged as provenance. Champion and production defaults remain unchanged.

Artifacts: `M-785_source_freeze.json`, `M-785_collection_progress.jsonl`, `M-785_startup_logs/`, and `M-785_data/20297436/`. Do not aggregate, retry, or infer strength from this run.

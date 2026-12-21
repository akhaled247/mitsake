# M1141 cold/warm first-decision integrity stop

**Status: INTEGRITY STOP; no cold/warm inference.** Five complete pairs were written. The sixth subprocess (cluster 22, frozen view/action hash `c3bde0fc57f5d82b0d73470466fc5e996a3810d93caa43ece7a48339035dbce8`) raised because one of its two calls returned an action that failed the worker's legal-play check. The script stopped immediately; three later pairs were not invoked. The incomplete pair is excluded.

The five partial cold/warm rows are retained only as process evidence and do not satisfy the preregistered eight-pair gate. No result summary or threshold decision is reported. The failing frozen public view will be audited in a separate diagnostic that records move kind, full action, legal-root membership, SearchStats, cap state, and each call separately.

Artifacts: `M1141_cold_warm_first_decision_preregistration.md`, `M1141_cold_warm_first_decision.py`, `M1141_frozen_fixtures.json`, and `M1141_progress.jsonl`.

# M1142 cluster22 legality and cold-start diagnosis

**Verdict: M1141 action failure did not reproduce; a large cold-start penalty did.** Three fresh subprocesses each generated 108 legal plays and returned the same legal play (`H7 VAX 26`) on both calls. All six SearchStats records completed. The M1141 invalid-action check failure remains unexplained and is not a reproducible engine defect on this view.

Cold first-call wall times were **1600, 1529, 1451 ms**; same-view warm calls were **183, 155, 151 ms**. Median cold/warm process CPU was **1531/156 ms**. Each call completed 24 depth-2 trials and selected the same action. Root move generation and native search-call timings stayed small and similar, while full decision/rollout wall included an additional **1.30-1.42 s** only on the first call.

Source audit explains the timing boundary: `native_search_choose_depth2` calls `_ensure_trie(view.lexicon)` before starting `native_call_started`; `_ensure_trie` initializes the Rust trie and synchronizes the NWL23 KLV2 table. That one-time initialization is included in `SearchAgent.choose` elapsed/deadline, but excluded from native-search timing. This is a concrete cold-process clock cost, not a per-position search cost.

The result supports a controlled explicit-prewarm feasibility screen. It does not yet support a strength claim or moving work outside competitive accounting. No production source/default/seed changes.

Artifacts: `M1142_cluster22_search_legality_preregistration.md`, `M1142_cluster22_search_legality.py`, `M1142_frozen_fixture.json`, `M1142_progress.jsonl`, and `M1142_results.json`.

# M1215 closeout: exact reply cache did not meet feasibility

The deterministic fixture with development seed 12150001 completed setup in 3.397 seconds: 40 board tiles, bag count 46, and 705 legal root actions. The candidate cached tree build did not finish within the registered 120-second parent cap. The parent terminated the worker before the tree completed. Durable progress contains only `fixture_build_started` and `fixture_ready`; there is no result JSON, compiled game, solver output, or cache count to report.

Decision: fail the registered feasibility gate and stop this M742 implementation path. The cache source and tests were scoped-reverted. Do not reuse seed 12150001. No strategic or strength inference is supported. M1214 also timed out during uncached tree construction on a different development fixture.

Evidence: `M1215_m742_public_reply_cache_implementation_preregistration.md`, `M1215_m742_cached_reply_feasibility_progress.jsonl`, and `mitsake/scripts/m1215_m742_cached_reply_feasibility.py`.

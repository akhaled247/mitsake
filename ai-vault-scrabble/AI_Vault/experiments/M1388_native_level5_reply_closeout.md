# M1388 closeout - native LEVEL5 reply shortlist passes clock/parity, terminal MP neutral

## Result

M1388 accelerated the opt-in `reply_eval=level5_mix` reply-selection hot path with the existing native top-32 static-equity shortlist, exact Python rerank, and full-generation fallback on ambiguous shortlist-cutoff ties. On the preregistered 8-root cohort, exact ordered top-three parity passed 192/192 root reply states (plus 24/24 smoke), all actions were legal in native equity top-six, and all 24 trials completed per decision. Two of eight root actions changed: index 2 (cluster 20303260, low_trail) and index 6 (cluster 20303302, mid_lead).

The action clock gate passed: `max_score` p50/p95/max 42.78/133.49/159.72 ms (mean 58.21 ms); `level5_mix` 570.07/778.10/819.82 ms (mean 551.42 ms), versus registered p95<=2,000 ms and max<=2,050 ms. At 12.307 decisions/game this projects 0.72 s vs 6.79 s of root chooser work; this is a projection, not a matched game-total measurement.

All 32 preregistered paired terminal worlds completed (4/root, same static-equity rank-one continuation). Both arms were 24-0-8 W-D-L. Mean paired match-point delta (level5_mix minus max_score) was 0.0/root (20,000-resample cluster-bootstrap 95% CI [0.0, 0.0]); mean spread delta +5.28125 (95% CI [-6.75,+22.59375]). Both changed roots had zero match-point delta in all four worlds: root 2 spread deltas +61,+95,-10,+95 (mean +60.25); root 6 -57,+159,-17,-157 (mean -18.0). The registered advance gates (+0.02 MP/root and CI lower >0) failed. No serious-opponent match, champion default change, or strength claim follows.

## Correctness and pre-outcome amendments

`_level5_mix_pick` previously seeded its RNG with Python's process-salted `hash(rack_key)`, making reply choice vary across processes. It now seeds from SHA-256 of a canonical encoding of the sampled rack key; weights and mixture semantics are unchanged. A regression test pins cross-process golden outputs. This deterministic-seeding fix and the exact-parity native shortlist are retained only in the opt-in `level5_mix` path; defaults are unchanged.

Four pre-outcome protocol amendments are preserved: 01 separated the parity-audit call from timed decision timing; 02 removed raw `Move` from smoke serialization; 03 replaced salted-hash seeding and fixed terminal move lookup to read the locked row; 04 injected `native_topk_static_equity` into the M1378 terminal helper exactly as M1383 does. Attempts 01-03 stopped before any terminal outcome was completed; their logs, partial locks, and zero-row progress files are retained as `M1388_attempt02_*` / `M1388_attempt03_*` and excluded. Run 04 completed the registered action and terminal stages. No roots, criteria, weights, world seeds, or engine seeds changed after any outcome.

## Validation

Full Mitsake suite command (`python -m pytest --tb=line --override-ini addopts= -q`) aborted at collection on the candidate with 15 `ModuleNotFoundError` errors (missing `scipy`/`psutil`). The identical command on clean committed baseline `b831f129` produced the same 15 collection errors, so the pre-existing-baseline exception applies; logs are `M1388_unit_suite.log` and `M1388_baseline_unit_suite.log`. Targeted changed-surface tests (`test_level5_mix_reply`, `test_agents`, `test_calibration_reply`, `test_search_reply_eval`, `test_native_capability`, `test_ex028_reply_calibration`, `test_ex036_reply_model`, `test_search_candidate_pool`, `test_rust_search_parity`) passed 42/42.

## Evidence

`M1388_native_level5_reply_preregistration.md`, `M1388_protocol_amendment_01.md` through `_04.md`, `M1388_source_freeze.json`, `M1388_actions_locked.json`, `M1388_terminal_progress.jsonl`, `M1388_terminal_results.json`, `M1388_run04.log`, and `mitsake/scripts/m1388_native_level5_reply.py`. Internal experiment seeds: engine 138810001-138810008, world 138820000-138820031, bootstrap 138830001. No official match seeds were reserved or used; `docs/plan/benchmark-seeds.md` was not touched.

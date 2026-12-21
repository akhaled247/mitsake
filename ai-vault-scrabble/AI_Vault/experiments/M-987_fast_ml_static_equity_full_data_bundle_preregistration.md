# M-987: static-equity depth-two vs rung-17 FAST_ML with complete runtime data

Status: **prospectively registered; no M-987 invocation yet**. M-985 failed at an opponent-side SIMMING endgame panic after context expiry; M-986 failed before BestPlay because its hand-built FAST_ML bundle omitted the English letter-distribution file. Neither route measured engine strength. M-987 preserves the same external question and registered decision gates while fixing the complete opponent data root. It uses a fresh worktree, fresh smoke seed, full data-directory snapshot, and independent hashes.

## Arms and matched conditions

- **Mitsake:** frozen source based on `cf6cd80f7ba9545256b1a399a4bfde6c51121958`; Rust native, depth 2, `equity_score_union`, 12 candidates × 8 trials, root reply `max_score`, inner reply `static_equity`, legacy utility/transition, uniform allocator/racks, exact endgame tile threshold 6, one worker, 5000 ms per-decision/depth ceilings.
- **Opponent:** Macondo S4 rung 17 `FAST_ML_BOT` / `macondo-fast-ml`, exact commit `14c080b576080ab38d090bfd238a83092f7f59d3`; unchanged M-972 telemetry bridge and binary (verify their recorded hashes); one worker and 5.0 s per-BestPlay context deadline.
- **Rules:** NWL23 and WESPA/double challenge, same Windows host, one worker each, seat-swapped pairs. This route makes no SIMMING/rung-18 or champion-default claim.
- **Opponent bundle:** copy the exact pinned Macondo executable to `.tools/m987-fastml-bundle/macondo.exe` and the **entire** `.tools/macondo-v0.13.8/data/` tree to `.tools/m987-fastml-bundle/data/`. This includes the separately verified NWL23 KWG/KLV2 and FAST_ML model, plus English letter distribution and any other runtime files. `macondo_client.py` sets helper `MACONDO_DIR` and `MACONDO_DATA_PATH` from `--macondo-dir`, so pass the bundle root. Freeze a recursive relative-path/SHA-256 manifest for every file in the bundle, compare it against the source data files and M-972's existing hashes, and fail closed on any missing or mismatched file. The full copied data tree is 25,413 files / 153.8 MB at registration.

M-986's failed `98600001` smoke is retired. It is not reused or pooled. The engine candidate remains an existing opt-in setting; no source behavior or default changes are part of this experiment.

## Smoke and official panel

Run exactly one new full-game smoke on `98700001`. Before launching, verify the full bundle tree, binary commit/build info, Go bridge/module hashes, loaded native hash, source freeze, and all expected data paths including `data/letterdistributions/english`. The smoke audit is outcome-blind and requires legal completion, exact opponent `FAST_ML_BOT`, unique sequential helper trace and game provenance, BestPlay entered and response present, helper rc 0, no timeout/CPU-limit/context error, elapsed values as nonnegative 100 ns multiples, positive opponent game-total lower wall bound, consistent positive Mitsake wall totals, terminal process status, no truncation, and all frozen hashes stable. Inspect integrity only. Any smoke failure retires `98700001`, closes M-987, and forbids retry or official invocation.

Only after smoke PASS, exact-scan all experiment JSON and seed registry for collisions. Reserve `20300875–20300974` as 100 clusters / 200 games, rehash all code/assets/config, and set the row `INVOKED_RETIRED` immediately before a single panel invocation. Any launcher attempt retires the full block. No seed substitution, retries, overwrite, prefix stop, outcome peeking, or post-result criterion changes.

## Frozen co-primary decision gates

For each of 100 seat-swapped pairs, compute Mitsake spread minus FAST_ML spread. Strength passes only if the pair mean is **at least +8 points** and its one-sided 95% Student-t lower bound (df=99) is **above zero**; report the two-sided 95% interval too.

Sum strictly positive Mitsake decision-wall times per game. For each FAST_ML helper call, treat raw Go time `d` ns as `[max(0,d-100),d+100)` ns; sum conservative lower/upper bounds per game, preserving zero as `[0,100 ns)`. For each paired cluster calculate Mitsake actual game-total wall divided by FAST_ML's lower-bound game-total wall. Efficiency passes only if the one-sided 95% Student-t upper bound on mean paired log upper-ratio, exponentiated, is **<1.00**. Both co-primary gates are required. Missing metrics or any integrity failure means no strength analysis. Heuristic metrics cannot substitute. No default promotion.

Commit only if this external hurdle passes with complete provenance and uncertainty and route-required correctness gates pass under `CONSTRAINTS.md`; otherwise do not adopt the candidate. Record exact evidence and keep the route closed.

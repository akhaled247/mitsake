# M-986: static-equity depth-two candidate vs Macondo rung-17 FAST_ML

Status: **prospectively registered; no M-986 invocation yet**. This is a fresh external ladder comparison after two independent barriers: M-985 reached the pinned v0.13.9 SIMMING endgame path and stopped on an opponent panic after context expiry; M-972 FAST_ML stopped before BestPlay because `macondo_client.py` set the helper's data root from `--macondo-dir`, which pointed to a checkout lacking NWL23 assets. Neither route measured engine strength. M-986 corrects only the local opponent package layout and evaluates the existing opt-in Mitsake policy against the highest lower rung with an independent BestPlay implementation.

## Question and arms

Does existing Rust depth-two `depth2_inner_eval=static_equity` achieve the registered external strength threshold against Macondo FAST_ML and use less actual whole-game decision wall under matched 5000 ms ceilings?

- **Mitsake:** frozen production source at base HEAD `cf6cd80f7ba9545256b1a399a4bfde6c51121958`, Rust native, depth 2, `equity_score_union`, 12 candidates × 8 trials, root reply `max_score`, inner reply `static_equity`, legacy utility/transition, uniform allocator and racks, exact endgame tile threshold 6, one worker, total decision/depth cap 5000 ms.
- **Opponent:** S4 ladder rung 17, `FAST_ML_BOT` / `macondo-fast-ml`, exact Macondo commit `14c080b576080ab38d090bfd238a83092f7f59d3`, v0.13.8 lineage; pinned `.tools/m972-bridge/macondo-cgp-bot.exe` and source, one worker, per-BestPlay context deadline 5.0 s. This is **not** the v0.13.9 SIMMING rung and no rung-18 claim is allowed.
- **Rules and data:** NWL23, WESPA/double challenge, same Windows host, one worker each. Build a frozen opponent bundle containing that exact Macondo executable and the separately pinned NWL23 KWG, KLV2, and FAST_ML model under `<bundle>/data/...`. Pass the bundle directory as `--macondo-dir`; the inspected Python wrapper sets helper `MACONDO_DIR` and `MACONDO_DATA_PATH` from that argument, so helper config resolves every asset within the same bundle. Rehash every file before smoke and panel. Keep the CGP bridge source/binary unchanged from its recorded M-972 hashes.

The engine candidate is an existing opt-in setting; M-986 makes no engine/default change. No results from M-972's failed smoke or M-985's incomplete panel may be pooled.

## Smoke, reservation, and integrity

Run exactly one fresh, nonofficial full-game smoke on `98600001`. It must finish legally and pass an outcome-blind audit: correct opponent BotCode/commit and data/model/helper/native hashes; correct NWL23/WESPA/knobs/worker counts; complete unique sequential helper calls and trace-to-game provenance; BestPlay entered/response present; helper rc 0, no timeout, CPU limit, panic, or context error; every raw elapsed value an integer nonnegative multiple of 100 ns; positive conservative game-total FAST_ML wall lower bound; consistent positive Mitsake wall totals; terminal process status; no truncation. Inspect integrity metadata only. A failed smoke closes M-986; do not retry it or launch official seeds.

Only after smoke PASS, exact-scan repository experiment JSON and the seed lifecycle registry for collisions. Then reserve `20300775–20300874` (100 clusters, 200 games) as `RESERVED_NOT_INVOKED`, freeze and rehash sources/assets/config, and set the row to `INVOKED_RETIRED` immediately before one 200-game seat-swapped panel. Any launch attempt retires the entire block, including a preflight rejection. No replacement, retry, overwrite, prefix stop, outcome peeking, or post-result criterion change.

## Primary gates

For each of 100 seat-swapped pairs, compute Mitsake spread minus FAST_ML spread. Strength passes only if pair mean is **at least +8 points** and its one-sided 95% Student-t lower bound (df=99) is **above zero**; also report the two-sided 95% interval.

For each game, sum Mitsake's positive decision-wall observations. For FAST_ML, each observed `d` ns is bounded by `[max(0,d-100), d+100)` ns because Go's pinned Windows monotonic source reads 100 ns ticks. Sum these into conservative whole-game lower/upper wall bounds; preserve zero as `[0,100 ns)`, never impute. Form paired cluster upper ratios from Mitsake total wall divided by FAST_ML lower-bound wall, combining both seats consistently. Efficiency passes only if the one-sided 95% Student-t upper bound on mean paired log upper-ratio, exponentiated, is **<1.00**. Both strength and efficiency are co-primary; heuristic scores and single-bundle benchmark output cannot substitute.

Any integrity failure means **integrity stop, no outcome analysis**. Missing metrics fail closed. No default promotion. Commit only if the registered external hurdle passes, provenance and uncertainty are complete, and route-required correctness checks pass under `CONSTRAINTS.md`; otherwise keep the candidate unpromoted and record the exact failure.

## Provenance correction for prior FAST_ML attempt

M-972 smoke `97200001` failed before BestPlay because the Python client overwrote `MACONDO_DATA_PATH` with `<macondo-dir>/data`. Its `--macondo-dir` pointed at the Macondo source checkout, not the separate data bundle. M-986's package layout places `macondo.exe` and pinned runtime data under one immutable bundle root, resolving the specific observed missing-NWL23 path. M-972's smoke seed remains retired and its official block remains reserved under its own lifecycle; neither is reused or mutated here.

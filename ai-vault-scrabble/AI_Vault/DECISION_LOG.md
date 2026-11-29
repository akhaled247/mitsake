# Decision log

Supersede a decision by adding a new id that points at the old one. Do not rewrite the old entry.

| ID | Decision | Rejected | Revisit |
| --- | --- | --- | --- |
| D-M412 | Reject the tested pooled-variance, flat-normal paired knowledge-gradient allocator; it increased regret vs paired sequential on the registered reused-root diagnostic. Keep all production defaults/champion unchanged. | No tuning on M-411 roots; no strength claim or fresh screen for this configuration | A materially different selection rule on new development roots; distinguish query-model failure from broader value-of-information failure |
| D-NWL23-EX175-ALIAS | Planned **EX-175** engineering SC-RUN on `20263351+` executed as **EX-178** (rust union depth-2). No duplicate EX-175 JSON; registry cites EX-178. | Re-running EX-175 as separate id | M-76 vault reconcile (session 77) |
| D-001 | Python 3.13 standard library for the engine. Details in `STACK_DECISION.md` | Rust, C++, Go, and a mixed stack, for this milestone | Profile shows we cannot reach ~50 replies/s after a Python pass, and a compiler is available |
| D-002 | Development lexicon is ENABLE. CSW24 is not vendored | Downloading or scraping Collins | A local path the user is allowed to use. Results must name the file |
| D-003 | First generator is an anchor-limited trie, checked against an independent enumerator | GADDAG or a minimized DAWG before the tests existed | Simulations need more than ~10 replies/s and a profile says the walk is the cost |
| D-004 | Default going-out rule is WESPA §5.1.4(a)(i), double the rack. `transfer` selects (ii). Six zero scores deduct both racks. Exchange requires 7 in the bag | North-American "both players pass twice" and exchange-with-one-tile | A tournament config file if we add a clock |
| D-005 | The engine rejects illegal words. It does not implement a challenge | Allowing phonies to stay if unchallenged, which WESPA permits | A separate challenge mode for human play. Engine-vs-engine stays adjudicated |
| D-006 | No clock and no overtime penalty in 0.1.0 | A fake clock that nothing reads | When matches are timed against another engine |
| D-007 | Heuristic constants in `evaluate.py` stay frozen after HY-001 | Editing them to fit the 30 games | A new preregistered sample, or a model trained on other games and tested on a locked set |
| D-008 | Profile-driven Python opts: O(1) board count, trie cross masks, skip generator connection re-check, cached lexicon | GADDAG rewrite or Rust port before measuring | Still below 50 opp reply gens/s; revisit compiled generator or simulation caching |
| D-009 | LRU `BoardGenContext` (anchors + cross masks keyed by board fingerprint + lexicon); per-search cache clear; stats on `SearchAgent` | Full `(board,rack)` play-list cache (0% hits on seed 0) | EX-006 shows no material speedup; keep for instrumentation only unless profiling shifts |
| D-010 | Opponent reply evaluation uses `generate_plays_max_score` (exact max score, count only) | Materializing full reply lists for `max(score)` | Root/candidate ranking still needs full `generate_plays`; changing search objective requires new experiment |
| D-011 | EX-008 native max-score path is **opt-in** via `SCRABBLE_NATIVE=1` + installed `scrabble_native` wheel | Default-on native before full-search benchmark | EX-010 shows sustained crowded gain but wheel is not bundled in default install; or parity regression |
| D-012 | EX-012: default SearchAgent reply stays **max_score** | Adopting `max_equity` after inconclusive +10.15 paired spread | New preregistered experiment on full rollout equity or deeper search |
| D-013 | EX-013: default SearchAgent rollout stays **legacy** (`score − reply + leave` on max_score path) | Adopting `equity_minus_reply_score` after inconclusive +2.13 paired spread and 18/40 wins | Preregistered follow-up with deeper search, more trials, or combined objective only if hypothesis is reframed |
| D-014 | `play_match` keeps a 120-turn safety guard (`TURN_GUARD`). A hit sets `end_reason="turn_limit"`, does not settle racks, and is excluded from win/spread aggregates. `match_eval` records `movegen_backend` and refuses to overwrite `--json-out` unless `--overwrite` | Treating a guard hit as a finished game, or deleting the guard | A measured legal game that exceeds 120 turns |
| D-015 | Do not add alpha-beta bound flags in `solve_exact` until a position inside the six-tile cap returns a root move or `score_diff` that disagrees with full minimax. Do key the table with `root_player` and `Lexicon.cache_token()`. Do key the native trie and the board-context cache with `cache_token()` rather than `id()` or `(name, path)`. | Adding flags with no failing fixture. Leaving `id(lexicon)` as a cache key after B-004. | A recorded root mismatch, or a profile that says the missing flags dominate node count |
| D-016 | EX-014: default rollout stays **legacy**. `root_playout_spread` remains available and is not the default. | Adopting it after paired mean +0.10, 95% CI −0.096 to +0.296, 1/40 games changed | A new hypothesis. Not a rerun of these 40 seeds with a reply-side bonus added after the fact |
| D-017 | EX-015: default `pair_trial_samples` stays **false**. Opt-in via `--search-pair-trial-samples`. | Adopting after paired mean +29.95 with 95% CI −13.4 to +73.3 and wall ratio 1.114 | A design that isolates per-decision ranking without reshuffling game-wide RNG; or a larger n with pre-specified analysis |
| D-018 | EX-016: keep **`pair_trial_samples=False`** and **`isolated_trial_sampling=False`** in production. Isolated CRN is opt-in only (`--search-isolated-trial-sampling` + optional `--search-pair-trial-samples`). | Adopting CRN after paired mean −2.25, 95% CI −35.0 to +30.5; mechanism probe shows only partial choice stabilization | HY-016 depth-2 with latency cap; revisiting sampling only if a new hypothesis ties variance reduction to spread |
| D-019 | EX-017: default `rollout_depth` stays **1**. Bounded depth-2 stays opt-in (`--search-rollout-depth 2`, cap 2500 ms) and is not a champion. | Running the 40-game match after native profile wall ratio 3.878 and a ~2448 s combined estimate. Revising §G or §K after seeing the profile | A new id whose reply and counter plays are cheap enough to pass a pre-registered wall ratio. Not another match of this cap |
| D-020 | EX-018: adopt **`generate_plays_best`** for depth-2 simulation (HY-019). Native profile ratio **1.025** ≤ 2.05; runtime estimate ~1016 s ≤ 1200 s. **No** strength match under EX-018. Default champion unchanged (`rollout_depth=1`, `legacy`). | Claiming HY-016 strength from EX-018 alone; defaulting depth-2 on without a new prereg match | New prereg if a depth-2 vs heuristic match is wanted |
| D-022 | EX-019: **invalid**. Combined wall 1361.38 s > 1200 s. No adoption. Observed paired mean +25.25 (95% CI −16.53 to +67.03) is not a strength verdict. Do not rerun seed base 20261010 under a higher ceiling. | Treating the positive point estimate as HY-016 support or as a rejection | A new id with a match-prefix timing gate and a cheaper depth-2 budget |
| D-023 | EX-020: 4-game prefix (seed 20261050) estimate 1505 s > 1200 s. **No** 40-game match. Cap 2500 depth-2 stays unadopted. | Running the reserved seed 20261110 after a failed prefix | A new id that changes cap or search budget before another prefix |
| D-024 | EX-022: do **not** adopt `equity_lead_floor`. `T=9.55` was the pre-specified median. Treatment mean spread **−0.675**, 95% CI **−31.28 to +29.93**. Combined wall **1339.8 s > 1200 s**. Default floor stays off. | A second threshold on seeds 20261130, 20261150, or 20261160. Treating −0.675 as beating the heuristic | A new id whose value is not a refit of this floor |
| D-025 | EX-023 narrow flip and EX-025 one-trial full flip: **no adoption**. EX-023 narrow mean **−23.6**, CI lower **−48.4**, wall **1525 s**. EX-025 mean **−36.3**, CI lower **−63.2**, wall **1438 s**. Full 4-trial equity reply was not matched (prefix ×10 = 1687 s). Default flip stays off. EX-024 does not start. | Another reply-scope or trial-count tweak on these seeds. Starting main-line depth on a failed non-inferiority gate | A value the heuristic does not already share, under a prefix that fits 1200 s |
| D-026 | EX-026: **no adoption**. Exact native replay of EX-021. Reply advantage explains the 37 overrides that remain on identical racks (HY-026). Shared racks also move the override rate from 0.596 to 0.413 (HY-027). Defaults stay depth 1, `legacy`, `max_score`, floor off, flip off, `decision_trace` off. | Treating either mechanism as a strength win. Adopting `pair_trial_samples` or a reply retune from this sample. A fresh-seed shared arm in the same comparison | A new id with one factor, a new seed, and a prefix that fits 1200 s |
| D-027 | EX-027: **STOPPED_AT_RUNTIME_GATE** / **NO_ADOPT**. No 40-game match. Native prefix seed 20261310 walls 37.16 s + 48.73 s. ×10 point estimate 859 s. CV of the eight game walls 0.455, so conservative estimate **1250.1 s > 1200 s**. Prefix JSON spreads are timing-sample fields only. Defaults stay `pair_trial_samples=false` and `isolated_trial_sampling=false`. | Ignoring the preregistered CV inflation because the unadjusted ×10 estimate is under 1200 s. Reporting a treatment effect from the prefix. Cutting trials or candidates inside EX-027 to fit the cap | A new id. Seed 20261310 stays a timing sample |
| D-028 | EX-028: **INCONCLUSIVE**. No adoption. Predicted vs realized reply-reduction Spearman **0.0084**, game-cluster 95% interval **−0.171 to 0.256**, 37/37 rows, wall 22.42 s. Defaults stay depth 1, `legacy`, `max_score`, sampling flags false. | Treating the interval as evidence the penalty is unrelated, or as a strength result. Adopting a reply retune or `pair_trial_samples` from this sample. Refitting the sign rule on these 37 rows | A new id with a locked one-ply margin endpoint on a fresh position sample. Not seed 20261120 or 20261310 |
| D-029 | EX-029: **RANK_SHIFT**. No adoption. Full candidate order changed on **96/109** rollout decisions (0.881). Mean Spearman **0.432**. Four-trial winner checksum **60** matches EX-026. | Calling the rank shift a spread gain. Adopting `pair_trial_samples` from this replay | Leave the champion at four independent trials until a strength id passes its own prefix |
| D-030 | EX-030: **SIGNAL** at trials 0 and 1. Notation changes **56/109** (0.514), override gap **0.266**. Secondary three-candidate cut also signaled (48/109, gap 0.211). No adoption. Champion stays 6×4. | Treating the signal as permission to run a two-trial or three-candidate strength match without a new preregistration and prefix. Reopening EX-027 | A strength id only with a new seed, its own conservative prefix ≤ 1200 s, and no reuse of 20261310 |
| D-031 | EX-031: **STOPPED_AT_RUNTIME_GATE**. No adoption. Native pilot 134.297 s for 2 games. Projection 1611.56 s. Projection plus pilot 1745.86 s > 1200 s. Main sample not started. Pilot margins are not a result. Champion unchanged. | Cutting the 16-game main sample after the projection. Pooling the two pilot games into a later mean. Reading a stage effect from those games | EX-032, same endpoint, heuristic-only trajectory so the search runs once per position. New seeds. Not 20261431–20261448 |
| D-032 | EX-032: **STOPPED_AT_RUNTIME_GATE**. No adoption. Measured heuristic-only pilot **106.588 s** (lexicon 1.860, replay 3.766, games 66.402 and 38.326). Projection **1279.06 s**. Combined **1385.64 s > 1200 s**. Main 16 games not started. Margins not used. Champion stays 6×4, both sampling flags false. | Reusing EX-031's 67 s/game figure. Shrinking this id to 10 games after the clock. Pooling seeds 20261510–20261511 | EX-033, same endpoint, main N=10, seeds 20261610+. The 10 comes from the slow-game clock, not from margins |
| D-033 | EX-033: **no adoption**. Main 10 games completed. Overall mean margin **−0.944**, 95% CI **−1.673 to −0.326** (HARM), 233 positions, 10 games. Late mean **−2.804**, CI **−5.173 to −0.666** (HARM). Early, middle, and bag-empty intervals include 0. Opening 17 positions is **UNDERPOWERED**, not a negative finding. Stage-difference intervals include 0. Pattern **SINGLE_STAGE_SIGNAL** (late harm only). Not a win rate. Champion stays 6×4, sampling flags false. | Treating opening's short sample as evidence against search. Calling the result stage-dependent. Promoting or disabling search from this proxy. Fitting a new bag cutoff on these games | A new id if the overall or late harm label is confirmed. Use stored positions rather than another full-trajectory replay. Held-out seeds 20261640–20261649 are still unused |
| D-034 | EX-034: **no adoption**. Offline only. Agreement rate **0.429** (CI 0.368 to 0.491). Disagreement mean **−1.654** (CI −3.086 to −0.571). Negative mass is **SPREAD** (worst 10% of negative overrides hold 0.358; worst game 0.172). 91% of harmful overrides score less. Exploratory score filter mean **+0.592** on the same 10 games is not a confirmation. Champion unchanged. | Treating the in-sample filter as a default. Calling component groups causes. Another full-trajectory stage study | EX-035, frozen rule, held-out seeds 20261640–20261649, not started |
| D-035 | EX-035: **INCONCLUSIVE**. No adoption. Frozen score filter on seeds 20261640–20261649. Filtered mean **−0.112**, 95% CI **−0.444 to 0.118**, 232 positions, 10 games. Leave-one-game-out reaches +0.029. Filter changed 85 moves. Unfiltered mean on the same rows **−0.922**, CI **−2.176 to 0.610**. Wall 356.976 s. 0 invalid. Champion stays 6×4, sampling flags false. No strength match. | Refitting the score cutoff. Adding another filter. Treating stage slices as the result | Investigate the reply model. Do not layer another decision rule on this proxy |
| D-036 | EX-036: **REJECT**. Prefix 10 games, seeds 20261641–20261650, native. Paired mean Δspread (max_equity − max_score) **−25.8**, 95% CI **−66.0 to +14.4**. Prefix gate (+5.0) **fail**. Main not run. Control vs heuristic mean spread **+23.8**; treatment **−2.0**. Wall 514.7 s. Default `reply_eval` stays **max_score**. | Adopting `max_equity` from this panel. Running main after failed prefix | New `EX-###` for a single non-reply intervention (e.g. rollout utility on held-out seeds with runtime gate) |
| D-041 | EX-041: **ADOPT**. `reject_score_sacrifice_override=True` default. P0 paired Δspread vs pre-guard champion **+53.25**, CI **+13.61 to +92.89** (40 games, seeds 20261601–20261640). Guard vs heuristic mean **+4.0** (was **−49.25**). Champion id `champion-guarded-legacy-depth1`. | Disabling guard without a new id after this panel | EX-042+ simulation budget if mean vs heuristic must clear +8 unpaired CI |
| D-R1-1 | **R1 rust engine scope** (owner 2026-10-17): **Rust default** for search/movegen after R1 parity + adoption record; `SCRABBLE_ENGINE=python` debug-only during migration. **Remove browser UI** (`web_server`, static `web/`) — not in R1. | Defaulting Rust before parity tests pass | R1 tasks in `tasks/todo.md`; spec `docs/spec/rust-engine-rewrite.md` |
| D-R1-3 | **R1-P Phase 2 ADOPT** (2026-10-17): SC-PERF-1 pass ratio **0.454** (`AI_Vault/experiments/R1_RUST_INTEGRATION_RECORD.md`). Default `SCRABBLE_ENGINE=rust`; opt-out `SCRABBLE_ENGINE=python`. Rust exact endgame on champion path. | Strength claims from wall time alone | Monitor `20261612` outlier (~917 s/game in R1-25) |
| D-R1-2 | **R1 plan approved**, implementation **not started** (owner 2026-10-17). Scope/timeline in `tasks/plan.md` § R1; tasks in `tasks/todo.md`. First slice when go: **R1-0b** (web removal) or **R1-0** per owner message. | Beginning R1-0b/R1-0 without explicit go | `DEC|R1-plan|ok|decision=APPROVED;implementation=HALTED` |
| D-S2-1 | **S2 spec approved** (`docs/spec/strength-toward-sc2.md`). OSS-only bet **no**; EX-045 **sequential** after EX-044 outcome. Proceed EX-044 simulation budget lane. | Re-litigating defaults without owner message | EX-044 prereg + runtime gate |
| D-044 | EX-044: **STOP_AT_RUNTIME_GATE**. Probe 4+4 @ `20261721`. Conservative 40-game estimate **5605.9 s > 1200 s** (point 3333.3 s, CV 0.682). Prefix/main not run. No adoption. | Running prefix after failed SC-RUN. Treating probe spreads as strength | New `EX-###` with lower simulation cost; optional EX-045 lane per owner sequential rule |
| D-045-0 | **Proceed EX-045** (SC1-close): depth-2 rust lane preregistered after D-044 STOP per D-S2-1 sequential rule. Seeds `20261761+`. No match until profile + SC-RUN gates. | Rerunning EX-044 config; defaulting depth-2 without adoption bar | `EX-045_depth2_rust_preregistration.md` stages |
| D-045 | EX-045: **STOP_AT_RUNTIME_GATE**. Profile ratio **0.638** pass (rust). Probe 4+4 @ `20261761`, `SCRABBLE_ENGINE=rust`. Conservative 40-game estimate **3157.2 s > 1200 s** (point 1935.0 s, CV 0.632). Prefix/main not run. **NO_ADOPT**; champion unchanged. | Running prefix after failed SC-RUN. Treating probe spreads as strength | New `EX-###` with lower depth-2 cost (cap, candidates) and fresh prereg |
| D-P1-1 | **P1-resume plan approved** (owner 2026-10-17 in-thread): initiative `P1-resume`, **EX-047** lane (depth-2 treatment `rollout_depth_ms_cap=1200` ms; control champion depth-1 @ 2500 ms), seeds **`20261801+`**, rust + venv for long runs. **EX-046** default **no**. Implementation **not** started this session; execute per `tasks/plan.md` + `tasks/todo.md` from **P1-0**. | Rerunning EX-045; starting long runs before P1-2 prereg | P1-2 prereg then owner gate before P1-4 profile (waived if cap already locked here) |
| D-047-0 | **P1-0 lane lock:** EX-047 cap **1200 ms** (treatment only), seeds **20261801+**, **EX-046 no** (OSS prefix deferred until internal SC-INT continue). Owner 2026-10-17 autonomous loop: **exit north star** = mitsake mean spread **> 0** vs pinned Macondo (OSS), not only heuristic SC-1. | OSS prefix without internal signal; rerunning EX-045 | EX-047 prereg + gates |
| D-047 | EX-047: **STOP_AT_RUNTIME_GATE**. Profile ratio **0.548** pass. Probe conservative **2089 s > 1200 s**. Paired Δspread **−18.25** on timing sample. **NO_ADOPT** depth-2 cap lane. | Prefix after failed SC-RUN | OSS remeasure EX-048 |
| D-048 | EX-048: **OSS north star met** (rust champion, no kwargs change). Macondo prefix mean **+11.5** (`20261851+`); main 20 mean **+24.1** (`20261871+`). Artifacts under `bench-external/EX-048_*`. Not a promotion event (D-R1-3 already default rust). | Claiming Quackle/CSW without data | Optional Quackle spike; tighten CI with more games if needed |
| D-S3-1 | **S3 spec approved** (`docs/spec/strength-phase-s3.md` v1, 2026-10-18). Initiative `S3-oss-harden`; EX-049 / Quackle spike / rust depth-2 per spec. Owner **halted** implementation same thread — no S3-1+ until resumed. | Starting long runs or native work without go | `tasks/todo.md` S3-0 done; resume at S3-1 when owner asks |
| D-049 | **EX-049 PASS** (S3-MAC). Macondo 40 @ `20261901+`, mean spread **+47.0**, 95% CI **[+21.0, +73.0]**, wall **289 s**. Rust champion unchanged. | Champion promotion from OSS panel alone | Optional EX-050 strength on rust depth-2 |
| D-S3-Q | **Quackle S3 spike HALT** — no binary in `.tools/`; ENABLE-fair protocol not ready. See `EX-S3-Q_quackle_spike.md`. | Quackle strength claim without fair lexicon | Future `EX-###` after protocol |
| D-S3-D2 | **Rust depth-2 mechanism landed** (S3-D2): `search_choose_depth2`, parity tests; **no** default promotion. Bag simulation uses ordered vec (Counter insertion order) for RNG parity with Python. | Defaulting depth-2 without EX-050 prereg | EX-050 paired study when SC-RUN allows |
| D-S4-1 | **S4 spec v2 approved** (`strength-phase-s4-macondo-ladder.md`, 2026-10-18). Harness + ladder state machine; improvement loop via future `EX-###` only. | Faking non-HASTY bots with `gen`+#1 | `EX-S4-BOT` / upstream CGP `BestPlay` |
| D-S4-BLOCKED | **S4 rung 3+ BLOCKED** on CGP oracle (partially superseded). Macondo Lua lacks `BestPlay` for `LEVEL*` / simming / elite. Rung 2 unblocked via helper (**D-S4-ORACLE-NL**). | Labeling `gen` panels as stronger bots | Per-bot `macondo-cgp-bot` builds or upstream Lua hook |
| D-S4-ORACLE-NL | **Track A shipped:** `macondo-cgp-bot.exe` + Python `cgp_bot` dispatch. A-6 smoke pass; **EX-051** prefix vs `macondo-no-leave` gate **significant_win** (mean **+61.6**, 10 games `20261941+`). HASTY ladder path stays Lua. | Using `BestPlay(HASTY)` as ladder HASTY without parity proof | Rung 3 helper or level-bot spike |
| D-S4-HPEG | **Rung 3 SKIP:** `macondo-hasty-plus-eg` not panel-ready — Macondo v0.13.8 `eliteBestPlay` nil `simmer` on opening CGP. **A-8** fast smoke: 10 level/static bots OK via helper. Next ladder probe: `macondo-level1-common`. | Faking HASTY+EG with HASTY or NO_LEAVE BestPlay | Upstream Macondo fix or custom endgame-only oracle |
| D-S4-B-APPROVE | **Track B approved** for S4 improvement loop (owner 2026-10-18). When ladder prefix is **crushed** / **significant_loss**, run preregistered internal strength EX (**EX-050** depth-2 first); re-probe same Macondo rung on **new seeds** after. Plan: `tasks/plan.md` (`S4-CLIMB-IMPROVE`). | Ad-hoc tuning between ladder games; default promotion without adoption bar | Next lever only via new `EX-###` after EX-050 disposition |
| D-S4-EX050 | **EX-050 NO_ADOPT.** Rust SC-RUN **PASS** (279.6 s conservative); heuristic prefix paired Δ **+0.40** &lt; +5 gate. Champion depth-1 unchanged. | Promoting depth-2 from ladder-only win | New `EX-###` if heuristic bar retried |
| D-S4-L5-D2 | **Ladder-only depth-2** cleared `macondo-level5-prob` (**EX-069**, mean **+70.8**, CI lower **+26.6**). Not a registry promotion. | Defaulting depth-2 from external ladder | EX-050-style heuristic adoption first |
| D-S4-SIMMING-DATA | **Partially resolved (2026-10-18):** NWL23 leaves borrow + `effective_cgp_bot_code` endgame fallback. Full `SIMMING_BOT` EG still lacks ENABLE1 alphabet in upstream helper. | Claiming elite/simming ladder **complete** without EX-081+ artifacts | Finish MITSAKE M-6–M-11 panels |
| D-MITSAKE-EG-FALLBACK | At `bag=0`, CGP simming bots use paired `*_NO_EG` code so ENABLE1 panels complete. Documented in `EX-061_simming_unblock_results.md`. | Pretending full EG simming ran on ENABLE1 without fallback | Upstream Macondo ENABLE1 alphabet or NWL23 lexicon panel |
| D-P2-EX071 | **EX-071 NO_ADOPT.** SC-RUN **PASS** (conservative **792.5 s**). Prefix paired Δ **−37.7**, SC-INT reject; no main. Default trials stay **4**. | Promoting trials=8 from Macondo EX-068 signal alone | **EX-072** depth-2 single-knob on seeds `20262171+` |
| D-NWL23-HASTY-ORACLE | **Approved option B (owner 2026-10-18).** NWL23 **formal** rung 1 = `macondo-hasty-cgp` (`BestPlay(HASTY_BOT)`). Lua `macondo-hasty` remains for ENABLE legacy / EX-049 continuity; EX-092–098 lua panels are historical only, not formal NWL23 clear. | Advancing on EX-093–096 without EX-099+; treating lua HASTY as NWL23 formal court after this DEC | **EX-099** prereg prefix on new seeds |
| D-NWL23-SUPERSEDE | **NWL23-MACONDO-ELITE** supersedes **MITSAKE-STRONGEST** and ENABLE-centric ladder promotion. ENABLE S4 fast-ladder clears and EX-080 depth compare **do not transfer** to NWL23 panels. **CSW24** migration deferred until **elite** exit on NWL23. Product default lexicon moves to **NWL23** per `tasks/plan.md`. | Treating ENABLE simming unblock (EX-061 EG fallback) as NWL23 ladder complete; defaulting depth-2 from ENABLE-only EX-069 without NWL23 guardrail | `tasks/todo.md` N-0…N-25; guardrail **EX-090** before ladder claims |
| D-NWL23-LADDER-HALT | **Ladder court HALTED** (2026-10-18 session 65). Formal rung 1 `macondo-hasty-cgp` **not cleared** on champion kwargs (EX-099/100 crushed/ambiguous). EX-101–104: equity rollout inconclusive; `max_equity` high-variance (+28.8/+18.5 prefixes, EX-104 main −7.0) — **no adoption**. N-20…N-25 **closed** (gated). Infra slice **complete** (`tasks/todo.md`). Resume only via new `EX-###` improvement + prefix on new seeds. | Promoting `max_equity` from two 10-game prefixes; advancing ladder on EX-093–096 probe wins without rung 1 clear | Policy/search audit EX; optional rust depth-2 on CGP HASTY with runtime gate |
| D-NWL23-RUNG1-CLEAR | **Supersedes halt for rung 1 only** (session 68). EX-122 prefix **significant_win** vs `macondo-hasty-cgp` with ladder court `equity_lead_floor=1e9` (+52.8, CI lower +2.4). NWL23 equity omits TW exposure when klv2. **Champion default unchanged** (`equity_lead_floor=None`). | Adopting equity-static floor into global champion without new EX | Rung 2+ panels with same court kwargs; revisit rollout when opponent is non-static |
| D-NWL23-RUNG2-CLEAR | **Rung 2 cleared** (session 69). EX-125 prefix **ambiguous** (+45.5, CI lower −6.6); EX-126 confirm **significant_win** (+103.5, CI lower +41.8) vs `macondo-no-leave`, same court kwargs. **Champion default unchanged.** | Treating EX-093 pre-court probe as formal clear; changing court kwargs after EX-125 | Rung 4 `macondo-level1-common` (skip HPEG); level bots may need rollout revisit (stochastic reply) |
| D-NWL23-RUNG12-HALT | **Formal climb blocked** at `macondo-level5-prob` (session 69). Equity-static court: prefixes ambiguous; 20g main EX-142 mean **+6.9**, CI crosses 0. Removing floor (EX-141) **crushed** (−47.7). Simming rungs **not started**. | Declaring rung 12 cleared on positive point estimates; defaulting rollout after EX-141 | New `EX-###` for level-5 reply/trials/depth-2; SC-RUN before simming |
| D-NWL23-RUNG12-L3-DEPTH2 | **Session 71:** EX-148 prefix +60.1 (95% CI crosses 0); EX-149 main **−6.3** ambiguous. Depth-2 @ 1200 ms without floor is **not** adopted for ladder clear. | Promoting from prefix mean alone | **EX-151+** soft equity floor or empirical reply fit |
| D-NWL23-RUNG12-CANDIDATE-KNOBS | **Session 70:** EX-143–146 under equity-static court — union pool, k=8, and combined amend all **ambiguous** (best prefix EX-144 **+48.9**, CI crosses 0). Code: `equity_lead_floor=1e9` ⇒ static equity over candidate set; depth/trials not effective levers. | Promoting union or k=8 from prefix means; multi-knob court without prereg | **EX-147+** move-gen/equity audit vs Macondo level-5, or preregistered partial-floor rollout risk panel |
| D-NWL23-SIM-1PLY-EG | **Session 73:** Macondo `SIMMING_BOT` endgame calls negamax with `plies < 2` → helper error. Harness maps to `SIMMING_BOT_NO_EG` when `unseen ≤ 7` and `unseen + on_turn_rack − 1 < 2` (mirrors `elite.go` endgame depth). NWL23 keeps full simming when plies ≥ 2. | Ignoring error; patching Macondo binary | Document in panel JSON notes if fallback rate is high |
| D-NWL23-SIM-HALT-CONFIRM | **Session 75:** Rung 13 **confirm tree exhausted** without `significant_win`. **EX-171** confirm **−20.2** (95% CI **−82.9** to **+42.5**); **EX-172** main 20g **−31.6** (**−87.7** to **+24.6**); **EX-173** backup **−14.1** (**−92.2** to **+64.0**). Best long-8 point estimate remains **EX-166** **−11.9** (held-out seeds). **No** simming court adoption; **no** fourth ms/trials knob without new hypothesis. | Clearing rung 13 on ambiguous CIs; promoting EX-166 kwargs to champion | Engineering (rust depth-2 cost parity, reply-model fit to nested MC) or owner review; **M-20** still gated |

Argument worth keeping: the domain notes wanted a GADDAG immediately because Quackle and Macondo use one. The skeptic's point was that an unchecked fast generator is worse than a checked slower one. The enumerator tests passed, and 40 ms is enough to play baseline games, so D-003 stands. It should fall once simulation, not correctness, is the bottleneck.

## M-376: shared-world covariance signal on bag-positive full-rack roots

M-376 completed the frozen 40-game cohort on seeds `20266639-20266678`. The corrected M-310 audit passed all games and 470/470 unseen-multiset checks with zero privacy violations. Forty roots completed 64 shared-world evaluations each. The preregistered median pair variance-saving fraction was 1.00 (root bootstrap 95% interval `[1.00,1.00]`); median mean paired/independent variance ratio was 0.513. This supports shared-world covariance as a mechanism for a later paired sequential-search experiment; it does not validate stopping, choice quality, compute savings, or playing strength. See [M-376 results](../experiments/M-376_bag_positive_return_covariance_results.md) and the frozen JSON analysis.

The first M-310 call used experiment id `M-376` although the panel/trace id is `M-376-observation`; it matched zero games. The failed audit is preserved, the filter was corrected to the recorded identifier, and the integrity gate passed before candidate analysis. A duplicate analyzer process was also stopped; the single completed output records its frozen input hashes. No production defaults, champion, M-301 seal, EX-182 court, or Git history changed.

## M-377: paired sequential selection-regret diagnostic

M-377 passed its preregistered diagnostic threshold on fresh seeds `20266679-20266718`: M-310 passed 40/40 games and 515/515 unseen checks with zero privacy violations; 36/40 roots completed, meeting the minimum of 30. Paired sequential halving minus independent uniform had mean holdout-regret difference −2.068 points (10,000-root-bootstrap 95% interval [−3.629, −0.635]); each method used 384 discovery evaluations/root, and the holdout used 256 fresh common worlds. Four roots timed out at the registered 240-second cap and were excluded without retries.

Descriptive means were 0.765 paired sequential, 1.241 independent sequential, 1.529 paired uniform, and 2.833 independent uniform. This suggests both pairing and allocation may contribute, but secondary comparisons were not inferentially tested. The evidence concerns selection under the existing depth-2 evaluator, not game outcomes, actual online compute, or strength. Route a fresh experiment to determine whether an integrated equal-compute online policy improves general play before considering any production change. No champion/default/EX-182/M-301 change.


## D-M387 ? Paired racing remains diagnostic; candidate support is next (2026-11-09)

M-387 met the registered legacy regret gate on 31 reused public roots (?3.847, bootstrap 95% [?6.318, ?1.633]); nine roots timed out. The evaluator interaction CI crossed zero. Keep the result scoped to shortlist-conditional move identification. Do not reopen M-380, change the champion/default, or infer competitive strength. Next test whether the 12-move candidate pool omits valuable legal moves before another allocator study.


## D-M389/390 ? Do not widen candidates blindly; fix the execution boundary (2026-11-09)

M-389 failed to show a gain from 48-way candidate support at a fixed 96-call budget (32 roots; +1.451 regret, 95% CI [?0.618,+3.730]). This does not establish general harm. M-390 had zero complete roots before the 2h cap, so protected-incumbent scouting is unresolved. The next effort must diagnose native-call tail latency and enforce hard process-level root caps. Measure scalar/batched throughput before preregistering another cohort. No strength/default/promotion claim.


## D-M414 ? Reject independent-start KG initialization (2026-11-10)

M-414 completed 30 fresh public roots at five methods x 96 discovery evaluations and 128 holdouts/root. Independent-start KG minus common-start KG regret was +2.710 points (game-cluster bootstrap 95% [+1.281,+4.214]), the opposite of the registered prediction. Reject independent per-challenger warm starts for this KG rule. All seeds 20267145-20267154 are spent. This is move-identification evidence only; champion/default/EX-182 and M-380/M-407 gates are unchanged. Next: evaluate top-two probability sampling at equal budget on fresh roots with independent holdouts.


## D-M415 ? Top-Two Probability gate failed (2026-11-11)

M-415 completed 30 fresh public roots at equal 96-call budgets with 128 holdout worlds/root. TTP minus paired-sequential mean regret was +0.350; game-cluster bootstrap 95% [-1.579,+2.153]. The registered improvement gate failed and uncertainty remains broad. Do not promote or tune on this cohort; no playing-strength inference. Seeds 20267155-20267164 are spent. Next work should test a different uncertainty model or search paradigm, not another posterior best-arm rule by default. Champion/default/EX-182 unchanged.


## D-M416 — Small-corpus spatial head signal not demonstrated (2026-11-11)

M-416 used only M-300 training and validation groups. The compact spatial logistic model did not beat a constant occupancy prevalence baseline: game-macro Brier delta +0.0000260, game-cluster 95% [-0.0001209,+0.0001678]. Eight validation groups are too few for strong conclusions. Record the exact small-model/small-corpus result as no signal; do not tune on the same validation set, open M-301 test, run a strength panel, or integrate the model. The label pipeline is reconstructable. Next assess the cost and diversity of a larger project-owned corpus with a new untouched test split. Champion/default/EX-182 unchanged.


## D-M417 registration — Expand spatial corpus under frozen split (2026-11-11)

Register fresh seeds 20267165-20267254 for 90 project-owned games with 60 training, 15 validation, and 15 sealed test groups. The unchanged M-300 teacher/schema collector is source/runtime frozen, with 18 serial five-game batches, 7,200s/batch and 8h total wall caps. M300 measured throughput projects ~5.15h collection. No retries/substitutions; any batch failure retires the full block. M-301 and M-417 test data remain sealed. Data collection only; no engine, champion/default, EX-182, strength, or ladder change.


## D-M417?419 ? Corpus audit passed; spatial signal remains below useful gate (2026-11-11)

M417 completed all 90 frozen games in 18,120.265s and passed the train/validation audit. Three >6s decisions show a telemetry gap: reported trial counters do not account for wall time, and root-generation instrumentation was absent. M418's transferred compact model failed its gate on train/validation. M419's frozen CNN showed a statistically separated but very small Brier reduction on the one-shot test (-0.00014535; CI [-0.00016789,-0.00012397]), far below required ?0.002; retire that split. Do not integrate or infer playing strength. Diagnose root-generation deadline accounting before another model direction. Champion/default/EX-182/rung 13 unchanged.


## D-M420 ? M417 latency outliers arise before capped depth-2 search (2026-11-11)

All three outlier states were exact-endgame eligible at threshold 6. Final frozen replays recorded exact solve medians 9.282, 10.527, and 14.117s, accounting for full decision medians 9,363, 10,628, and 14,121ms. Native depth-2 was not called; post-exact Python root generation was 3.6?105.1ms. Exact solving precedes the capped depth-2 branch, and its time directly accounts for the overrun. Route to M421 exact-solver budget diagnostic. No champion/default/EX-182/rung change.

## D-M444 — Count-only native rack mobility clears synthetic gate (2026-11-12)

The count-only Rust movegen path preserved the exhaustive M441 mobility choice on all six fixtures and sampled Python/Rust legal-move sets on all 36 checks, at 55.428 seconds against the frozen 60-second cap. This is a narrow synthetic feasibility pass only. It licenses a preregistered source-feasibility pilot; it does not establish general strength or authorize a default/champion change. Keep M431 opt-in and preserve EX-182.

## D-M445 — Rack mobility passes source-feasibility screen (2026-11-12)

Five paired fresh seeds completed for greedy, static equity, and count-only rack mobility. Mobility qualified 4/5 game groups versus 2/5 greedy and 1/5 equity; the batch took 97.320s. The preregistered exploratory gate passed. This does not establish statistical superiority or move quality. Proceed to M446 with the existing M439 confirmation criteria unchanged; keep M431 opt-in/default-off and preserve EX-182/champion.

## D-M446 registration — Independent rack-mobility source confirmation (2026-11-12)

Reserve 30 fresh paired seeds and retain M439's >=12/30 source-yield floor and exact paired McNemar/Holm significance gate without changes. The M445 pilot only informs feasibility; it does not supply confirmation evidence. Keep public-only telemetry and preserve the M431/EX-182/champion gates.

## D-M446 — Rack-mobility source confirmation passes (2026-11-12)

Mobility reached 20/30 qualifying groups versus 4/30 greedy and 11/30 equity. Paired exact McNemar tests with Holm correction yielded p=.000145 and .03178, passing the unchanged M439 source gate. This is source-distribution evidence only. Preregister a new M431 cohort with public eligibility audit before validation regret access; keep M431 opt-in/default-off and preserve EX-182/champion.

## D-M447 ? Public M431 cohort gate passes (2026-11-12)

The fresh mobility cohort passed public integrity/privacy checks. Eleven of fifteen validation groups contain one or more bag-empty, combined-rack<=6, slate>=16 states (22 rows). The preregistered five-group threshold is met, so run M448 on validation only. No move values or actions were opened in M447. M431 stays opt-in/default-off.


## D-M448 ? M431 timeout mechanism not activated (2026-11-12)

All 22 validation positions solved exactly in both arms with identical actions and zero regret delta; the slowest decision took 1.449s. Classify under the preregistered rule as no signal, not as evidence against the incumbent on positions that time out. Do not reuse slate width >=16 as the sole complexity filter. Preserve M431 opt-in/default-off and EX-182/champion. Route to rack-specific exact-complexity discovery.

## D-M449 — Development descriptor signal only (2026-11-12)

On nine M447 training states from five games, summed native opponent reply counts across legal root plays correlated with exact nodes at Spearman rho=.650, above slate width rho=.353. The sample is small and clustered; rack size had similar correlation (.685), and one-ply branching does not explain all runtime variation. Record an exploratory signal only. No predictor threshold, strength claim, or production change. Next preregister a fresh held-out public-state diagnostic before examining any new exact-cost outcomes.

## D-M450 — Reply-sum descriptor does not replicate (2026-11-12)

On 19 fresh positions across 13 game groups, reply-sum rho=.460 was slightly below slate-width rho=.467 and far below the preregistered +.10 difference. Do not use reply sum as a timeout predictor. Exact node count is not explained by one-ply branch volume alone.

## D-M451 — Root ordering mechanism on development states (2026-11-12)

On nine M447 training positions, actor-favorable immediate-score-first root ordering preserved exact utilities/legal actions and produced 9/9 lower node counts (geometric mean ratio .427). Reversed ordering worsened nodes. This is a development mechanism signal only; preserve root-order mode 0 as default and validate before any strength use.

## D-M452 — Root-only ordering misses held-out gate (2026-11-12)

On 19 fresh positions across 13 groups, actor-score-first preserved exact utility but achieved only a 3.2% geometric-mean node reduction and improved 6/13 groups; both preregistered thresholds failed. Root order affects alpha-beta work, but this static root-only rule is not a reliable general speedup. Do not tune a contextual switch on M452. Next test fresh development positions with shallow/PV-informed internal ordering.


## D-M456 ? Public opportunity gate closed (2026-11-12)

M456's audit passed schema/privacy checks but found only seven eligible high-branch positions across four of ten games, below its five-game-group analysis minimum. No exact values or actions were opened. This is data feasibility, not an algorithm result. Keep its fixed cohort closed.

## D-M457 ? Invalid launch before collection (2026-11-12)

The copied supervisor invoked the M456 worker; its output guard rejected the existing M456 trace path. No M457 game was collected. Preserve the incomplete manifest and freeze. Do not reuse M457 seeds; corrected M458 uses a new reservation and validates the worker path during preflight.

## D-M458 ? Two-ply prefix ordering fails tail gate (2026-11-12)

On 36 exact positions across 18 fresh training games, every mode preserved legal moves and exact utilities. K=8/16/32 wall GM ratios were .894/.843/.812, but worst-group ratios were 2.865/2.287/2.303; no arm met the registered 2.0 tail ceiling. Full two-ply was slower (wall GM 1.033). Retain the node-saving signal and position-specific failures; do not promote or seek held-out confirmation from this no-go.

## D-M459 ? Fixed displacement limits erase gains (2026-11-12)

On reused M458 development states, D2/D4 limited the worst group ratio to 1.186/1.304 but produced node GM 1.037/1.068 and wall GM 1.032/1.083. Both missed the frozen gate. Reject fixed displacement limiting; next investigate a selective trigger whose screening cost is bounded before applying broad two-ply ordering. Mode 0 stays the default.

## D-M460 — Baseline-first utility screen fails (2026-11-12)

On reused M458 development positions, the gated K=8 trigger preserved legal moves and exact utility but did not reduce nodes relative to ungated K=8 (GM .761 for both). Gated wall GM was .925, only 12/18 groups improved, and worst group was 3.163x; all gates failed. Reject this specific trigger; no threshold tuning. Next test keeping the baseline-first action fixed, then reordering only remaining root actions. Production default remains mode 0.

## D-M461 — Baseline-first preservation remains insufficient (2026-11-12)

On reused M458 development positions, preserving the first root action reduced K=32 nodes (GM .819) but wall GM was .915 and the worst group ratio 2.32; K=8 was neutral. Reject both for promotion. Next test a different search procedure, not another rank threshold.

## D-M462 — Root PVS advances to fresh validation (2026-11-12)

Root-level PVS preserved legal moves and exact utility across all 36 reused M458 positions. Wall GM=.766, node GM=.735, 15/18 groups improved, worst group=1.299; the frozen development gate passed. Advance only to an independent fresh validation cohort. No promotion or strength claim yet; production mode 0 remains unchanged.


## D-M463 ? Fresh root-PVS timing validation passes (2026-11-12)

On 19 eligible exact positions across 14 fresh validation games, root PVS preserved exact utility and legal choices; wall GM=.851, node GM=.823, 12/14 groups improved, worst group=1.089. The registered timing gate passed. This confirms search-cost reduction only, not game strength. Continue by testing PVS in deadline-bounded exact solves under equal budgets; do not change default or claim a Macondo ladder gain.


## D-M464 ? Bounded PVS joint gate fails (2026-11-12)

On 36 M458 development positions, bounded PVS completed 23/36 vs 20/36 at 100ms; 31/36 vs 27/36 at 300ms; and 33/36 each at 1000ms. All completed utilities matched exact oracle and all moves were legal. Node GM ratios among paired completions were .934/.845/.687. The preregistered gate failed because the 300ms median-node condition and 1000ms completion-gain condition were missed. Retain the completion signal as exploratory only; do not change the gate. Next preregister an independent fresh multi-budget validation with game-group inference and multiplicity control.

## D-M465 — Bounded PVS signal remains unconfirmed (2026-11-12)

M465's fresh cohort passed legality and exact-utility parity on 94 positions across 45 game groups. PVS completed 50/48, 67/63, and 83/80 positions at 100/300/1000ms. Only 2/4/3 groups favored PVS and none favored baseline, but 43/41/42 groups tied; Holm-adjusted positive sign-test p-values were .250/.1875/.250. The preregistered validation gate failed. Do not call this a strength gain or advance to Macondo screening. Keep mode 13 opt-in and production defaults/champion/EX-182 unchanged. M464's bounded-completion signal is unconfirmed; one larger fresh replication is reasonable only with the same fixed candidate, budgets, endpoints, and multiplicity procedure. See `experiments/M-465_bounded_pvs_validation_results.md`.

## D-M466 — Bounded root PVS replicates; advance to exploration screen (2026-11-12)

M466 completed 360 fresh games and audited 533 eligible exact positions across 267 groups. Every bounded result was legal and matched exact oracle utility. PVS completions were 312/284, 410/380, and 484/471 at 100/300/1000ms. Group-level Holm-adjusted positive p-values were 1.94e-6, 2.79e-9, and 1.22e-4; no significant harm appeared. The frozen validation gate passed. This establishes a small-endgame compute benefit, not move-quality or whole-game strength. Advance only to the preregistered five-game matched-budget Macondo exploration screen; preserve defaults, champion, and EX-182. See `experiments/M-466_bounded_pvs_replication_results.md`.

## D-M467 � screen stopped at frozen compute gate (2026-11-12)

M467 control telemetry exceeded the preregistered 1,200 ms total Mitsake decision ceiling in 9 of its first 16 search-seat turns (maximum 1,459.917 ms). Stop before treatment; retain the partial trace and retire all five reserved seeds without replacement. This invalidates the screen's feasibility gate and provides no evidence about mode 13's playing strength. Before another Macondo panel, isolate fixed-state decision timing and determine whether the intended cap is enforceable under the configuration. M466's bounded exact completion replication remains valid. No champion/default/EX-182 change. See experiments/M-467_matched_budget_pvs_macondo_screen_results.md.

## D-M468 to D-M470 � Establish warmed deadline slack (2026-11-12)

M468 showed reserve 250ms reduced observed fixed-state deadline overruns from 8/16 to 1/16 but failed its zero-overrun gate; one cold first control call was confounding. M469 warmed the native bridge and got 0/16 treatment overruns at 300ms, but only 2/16 control overruns, below the exposure threshold. M470 widened to 32 states across four fresh trajectories: 0/64 treatment over 1,200ms at 300ms reserve (maximum 1,084.0ms), versus 10/64 control overruns. This passes a timing-feasibility gate only. Advance to M471's frozen five-game screen with warmup and equal reserve in both arms. No move-quality, strength, default, or promotion inference from M468-M470.


## D-M474 ? bounded-PVS screen does not advance (2026-11-12)

M474 completed the preregistered five-game paired screen under the frozen seeded Macondo helper. All ten games completed; no illegal moves, harness failures, or Mitsake decision overruns. Treatment compute was 0.5% lower per game than control. Seven exact-eligible decisions occurred, but treatment completed 1 exact solve versus 6 control, failing the required treatment >= control + 1 gate. Paired mean spread delta was -9.4 (per-seed +122, -97, -47, +30, -55), which passes only the non-crushing screen. Do not advance to confirmation; no strength, champion, default, or EX-182 inference. Because eligibility arose on divergent trajectories, next isolate solver completion conditionally on identical endgame states before deciding whether the mechanism itself regressed. See `experiments/M-474_seeded_pvs_screen_results.md`.


## D-M475 ? bounded-PVS conditional timing does not explain M474 exposure (2026-11-12)

On seven identical M474 endgames, mode 13 completed one additional state at 300ms (6/7 vs 5/7), tied at 100ms (5/7), and tied at 900ms (7/7). All completed pairs agreed on exact score; all returned actions were legal. This is a small retrospective diagnostic, not strength evidence. It suggests the M474 1-vs-6 whole-game solve count is primarily opportunity exposure; the solver has no completion advantage at the matched 900ms budget on these states. Do not repeat this set or advance the solver branch. See `experiments/M-475_identical_endgame_pvs_replay_results.md`.


## D-M476 ? optimized rack posterior still misses compute matching (2026-11-12)

The M406 deadline-aware native posterior completed a fresh seeded five-game screen and passed the non-crushing gates (treatment mean -23.4, score rate .20; control -1.6, .60). All ten games completed with no illegal moves or >6,000ms Mitsake decisions. However treatment mean total decision compute/game was 58,188ms versus 52,570ms control (+10.69%), beyond the frozen ?5% gate. M310 selected 20 states/arm and reported no data-integrity errors; 3 control and 1 treatment positions hit its 6s analysis cap. Do not run confirmation; retire conditional seed blocks 20268153-177. No strength/default/champion/EX-182 inference. The per-game spread comparison is not equal-compute evidence. See `experiments/M-476_native_deadline_posterior_screen_results.md`.


## D-M477 - deadline-truncated likelihood prefixes carry no demonstrated signal (2026-11-12)

On the frozen high-cost M403 state, five 500ms calls completed 3, 3, 4, 4, and 4 of 64 rack likelihoods. Weighted-prefix TVD to the full-64 posterior exactly matched unweighted-prefix TVD in all five repetitions (0/5 weighted closer). Raw-prefix salvage is falsified; do not pass partial rack weights to search. Ordinary states completed all 64 calls, and states 1 and 2 showed weighted posteriors closer than their unweighted proposals, suggesting the next diagnostic should test impact on root action values and regret. This development replay makes no strength claim and changes no defaults. See `experiments/M-477_deadline_partial_posterior_diagnostic_results.md`.


## D-M478 - no demonstrated one-reply decision value from posterior sampling (2026-11-12)

On 25 paired decisions across five reused M476 public states, posterior sampling changed 5 moves. Under the independent shared-rack one-reply reference, per-state median regret delta was exactly 0.000 in all five states; the mean of these medians was zero, falsifying the preregistered hypothesis. The per-state mean delta was slightly negative in state 2 (-0.020 points) and positive in state 4 (+1.749); the changed moves were mixed. All 25 posteriors completed. This is development-only and does not test full depth-2 utility or generalize to new games. Keep defaults unchanged. See `experiments/M-478_posterior_decision_value_results.md`.

## D-M479-D-M481 - retire common posterior worlds as a general regret improvement (2026-11-12)

M479 was invalid as an equal-budget comparison: its paired-world loop continued dispatching fallback trials after deadline (18/25 overruns, maximum 5,386ms). M480 isolated and fixed that loop-boundary defect; on the same pairs it reduced fallback evaluations 7,725 to 226 and maximum overrun to 193ms while preserving equal root coverage per admitted world. M481 then reran the regret comparison with the repaired loop. It passed the preregistered median-compute tolerance (+24ms paired median) but improved median regret in only one of five states; the equal-weighted mean was -0.209 points. Retire this specific CRN approach. The state-4 improvement is a narrow lead only, not a strength result. No defaults or champion change. See M479-M481 experiment reports and raw artifacts.


## D-M482 - do not use the 8-world leverage pilot for compute allocation (2026-11-12)

Corrected analysis excludes five opening states per preregistration. On 15 eligible states/five games, LO game-out RMSE skill was -0.1216, Spearman .3509, runtime median/p90 595.31/1,996.67ms. Both predictive and runtime gates failed. Keep all defaults/champion unchanged; do not retune this sample count on M482. The correction uses stored values only and supersedes only the original attempt-2 CV. Next pursue a fresh descriptor diagnostic for sparse action sensitivity with held-out games; no strength inference. See `experiments/M-482_decision_leverage_results.md`.


## D-M483 - use the full-depth-2 reference before building proxy predictors (2026-11-12)

The M482 one-reply proxy changed its selected action in only 1/15 states, but source review found that proxy does not match Mitsake's production depth-2 search. M483 established that fixed-world native depth-2 values are feasible: 768 candidate/world calls completed in 18.45s on one development state. Defer descriptors aimed at the one-reply proxy. Register a fresh-state full-depth-2 posterior-versus-uniform regret diagnostic; no strength inference. See `experiments/M-483_depth2_reference_feasibility_results.md`.


## D-M484 - no posterior decision-value screen signal (2026-11-12)

M484 completed 15 eligible states/5 fresh groups using 32-world pilot selection and independent 128-world full-depth-2 references. Mean posterior-reference advantage was -0.153 points/state; game-cluster bootstrap 95% [-2.069,+1.971]; only 2/5 groups positive. Preregistered mean, group-consistency, and interval gates all failed. Posterior/uniform reference best actions differed in 5/13 updated states (M482 one-reply: 1/15), so evaluator mismatch mattered, but no average benefit was demonstrated. Two updates used uniform fallback. No 20-game confirm, no strength inference/default/champion/EX-182 change. The runner failed to persist individual reference-world returns, so the preregistered paired-world uncertainty is missing; record as a reporting deviation and retain only the already-failed primary disposition. See `experiments/M-484_full_depth2_posterior_regret_results.md`.


## D-M489 ? reject 1.2s inference-simming panel as infeasible (2026-11-12)

The opponent helper exceeded its 1.2s context during an endgame and panicked; M489 block 20268228?20268247 is retired by its preregistered rule. Do not interpret its seven completed games as strength. Run M490 at a matched 3,000ms cap on both engines to test feasibility before considering any larger characterization. No official ladder, default, or champion change.

## D-M491 ? no evidence of inference-simming strength gap at 3s (2026-11-12)

Twenty fresh games produced mean EX-182 spread +1.6 with t95 [-48.7,+51.9], 8?12. The interval is inconclusive; predicted negative Mitsake spread is unsupported, not falsified. Next isolate inference in paired common-seed ablation M492. No ladder/default/champion change.

## D-M492 ? retire paired inference ablation after Macondo endgame panic (2026-11-12)

Macondo v0.13.9 SIMMING_BOT timed out and panicked in endGameBest on an empty candidate list at a 3s context. The plain arm stopped after nine complete games and a partial tenth; the inference arm never ran. Retire all paired seeds and make no strength inference. First establish runtime feasibility at 10s on fresh seeds (M493).

## D-M493 ? 10s Macondo contexts pass feasibility (2026-11-12)

Both SIMMING_BOT and SIMMING_INFER_BOT completed five common-seed games at 10s contexts with zero truncations or panics. This is feasibility only, not strength evidence. Proceed to fresh 20-pair rack-inference ablation M494; exclude all M493 games from strength analysis.

## D-M494 ? no supported Macondo inference effect at 10s (2026-11-12)

Twenty common-seed pairs yielded inference-minus-plain Mitsake spread +15.55, paired t95 [-17.61,+48.71]. The criteria for benefit and harm both fail. Keep the hypothesis unresolved and run an independent 40-pair replication on fresh seeds; do not pool the prior sample into the primary estimate. No ladder/default/champion change.

## D-M495 ? inference ablation has no stable effect (2026-11-12)

M495 estimate was -15.50 with t95 [-43.54,+12.54], inconclusive; M494's independent 20-pair estimate was +15.55 with a wide interval. Opposite signs and broad intervals do not support a stable inference effect. Do not repeat the identical ablation. Shift to M496 transformer-model transfer replication. No ladder/default/champion change.

## D-M496 ? retire transformer comparison after runtime setup failure (2026-11-12)

M496 Macondo used ONNX Runtime 1.17.1 because the launcher omitted `MACONDO_ONNX_RUNTIME_LIB`; Mitsake made its opening move, then Macondo failed before any game completed. Retire the full block; no strength data. Set the pinned 1.29.1 DLL explicitly and repeat only on fresh M497 seeds.

## D-M497 ? do not rerun transformer panel until ORT path is diagnosed (2026-11-12)

The helper continued to use ORT 1.17.1 despite MACONDO_ONNX_RUNTIME_LIB pointing at the pinned 1.29.1 DLL; Mitsake's opening turn was recorded before Macondo failed. Retire all M497 seeds. Source suggests the config key should bind, but effective path selection is unverified. Use a standalone config/ORT probe before any fresh model comparison.

## D-M498 ? transformer model effect remains unconfirmed (2026-11-12)

Forty paired seeds gave selfplay-minus-default +4.975, 95% paired t [-27.68,+37.63], inconclusive. This fresh estimate reverses M487's small-sample direction. Run one 100-pair independent replication, with no pooling or criteria change, then retire the model-transfer direction absent a clear signal.

## D-M499 ? retire self-play transfer prediction for Mitsake matchup (2026-11-12)

M499's 100-pair estimate was +19.61 selfplay-minus-default Mitsake spread, paired t95 [+2.93,+36.29]. Default `macondo-tf` is measurably tougher for EX-182 than `macondo-tf-selfplay` at the tested budget. Do not repeat model-transfer exploration in the same direction; characterize EX-182 against default on fresh M500 seeds. No official promotion/default/champion change.

## D-M500 - direct transformer matchup remains unresolved (2026-11-12)

M500 completed all 200 fresh games with no truncations. Mitsake mean spread was -7.73 (95% t interval [-20.71,+5.25]), W/D/L 88/2/110. This meets neither side's preregistered strength criterion. Seat-stratified means were +9.78 when Mitsake started and -25.24 when second (100 games each); treat the gap as a diagnostic observation pending independent replication. Do not change defaults, champion, or promotion status. Next: source-audit seed/deal reproducibility under reversed seats, then preregister a fresh seat-swap diagnostic if pairing assumptions hold. Do not pool M500 into it.

## D-M501 - retire paired-seat block after thread-setting mismatch (2026-11-12)

M501 used `GOMAXPROCS=1` but omitted the helper's actual `MACONDO_BOT_SIM_THREADS=1`; observed per-turn runtime departed materially from M500. Stop and retire all seeds 20268778-20268877. Five games completed, one was partial; preserve the 140-row turn file and do no score analysis. No strength inference. Continue the seat-swap hypothesis only on fresh M502 seeds after explicitly freezing the helper's thread control. See `experiments/M-501_seat_swap_diagnostic_failure.md`.

## D-M502 - retire seat-swap block after wrong helper selection (2026-11-12)

M502 selected the default helper because `MACONDO_CGP_BOT_EXE` was not set; the default binary ignored the frozen 1.2-second decision override. The correct helper is `.tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe`. Retire seeds 20268878-20268977 after one complete and one partial game; preserve 32 turn rows and do no analysis. M503 uses fresh seeds and explicitly freezes the helper path. No strength inference. See `experiments/M-502_seat_swap_diagnostic_failure.md`.

## D-M503 - retire seat-swap block after data-path mismatch (2026-11-12)

M503 selected the correct cgo-1p2 helper but inherited `data-path` from the user's v0.13.8 config; `MACONDO_DIR` did not override Viper's `MACONDO_DATA_PATH`. The first game failed before completion. Retire all seeds 20268978-20269077 and preserve partial telemetry without analysis. M504 explicitly binds the frozen v0.13.9 data directory. No strength inference. See `experiments/M-503_seat_swap_diagnostic_failure.md`.

## D-M504 - seat-assignment signal is unresolved (2026-11-12)

M504 completed 100 same-deal seat-swap pairs. Search-start minus search-second spread was +31.27, paired t95 df99 [-0.70,+63.24]; the preregistered lower-bound gate failed. Pair-averaged spread was -3.63, 95% CI [-15.89,+8.64], W/D/L 94/0/106. This does not support a seat effect or overall advantage, though the point direction matches M500's exploratory split. Do not pool M500/M504. Run one larger independent 200-pair confirmation to resolve the large but uncertain seat-assignment contrast; retain all M504 criteria and no promotion inference.

## D-M505 - joint seat assignment effect replicates; overall edge remains unresolved (2026-11-13)

On 200 fresh same-deal pairs (400 games), start-seat minus second-seat spread was +26.66, paired t95 df199 [+4.79,+48.53], passing the preregistered lower-bound gate. Pair-average spread was -3.45, 95% CI [-11.93,+5.04], W/D/L 179/1/220; this does not establish general or pooled strength superiority. The confirmed contrast is the joint seat assignment, including which initial rack each engine receives, not an isolated move-order effect. M500/M504 are not pooled. Next isolate move order while holding the initial rack assigned to each agent fixed in M506. No official EX-182 promotion/default/champion change.


## 2026-11-13 ? M506 disposition

Retain the M506 seat-reversal result as an attrition-affected diagnostic only. It estimates a positive conditional start-minus-second contrast with 199 complete pairs, but one process interruption retired seed 20269518; no retry/replacement was made. The exact 200-pair confirmation gate is incomplete. The +5.45 M505-minus-M506 rack-assignment component is inconclusive, and the M506 pair-average spread is negative. Do not change the champion, EX-182 defaults, or strength claims. Next research should test a preregistered opening-rack-quality ? move-order interaction on fresh seeds or first establish an exact counterexample to hidden-information leakage in deeper reply search.


## D-M507 - retain information-set repair as opt-in; no strength inference (2026-11-13)

M507 passed the deterministic oracle (101/101), confirmed the legacy future-refill visibility leak by source audit, and passed legal-move/court and fixed-state native feasibility checks (two full depth-2 trials in 1.417s). Retain the new `counter_search_expected` as an opt-in research mode. Eight worlds remain an approximation and one-state timing does not establish practical competitiveness. Do not change defaults, champion, EX-182, or make a strength claim. Next preregister a bounded, public-state comparison of eight-world response estimates/runtime against a larger fixed-world reference; only then consider a fresh-seed, compute-matched exploratory strength panel.


### M507 preregistration deviation

Native runtime feasibility and legal root output passed, but the planned fixed-Scrabble-position native reply/value parity check was not completed. The synthetic oracle validates the decision rule independently and the source audit validates draw order; neither proves the native selector returns the exact expected reply on a controlled tile fixture. Keep all strength testing gated. Next add a reproducible native fixed-world seam and exhaustively compare reply choice/value against the independent reference.


## M515: close fixed-four-world response package

M515 completed its frozen 20-pair panel, but the 1,200ms Mitsake decision limit was exceeded four times (3 control, 1 treatment), invalidating paired strength inference under the registered compute condition. The mechanically computed paired mean was -51.4 (nominal t95 df19 [-109.2,+6.4]) and failed the preregistered confirmation rule; report it as descriptive only. Do not repeat unchanged K4 or pool with M513/M514. Redirect to selective compute allocation, with hard deadline enforcement and fresh public-state diagnostics. No production default, champion, or EX-182 court changes.


## M516: response-racing mechanism passes discovery gates

On 16 fresh public states (8 game clusters), paired-world elimination achieved 0.000 mean regret, 100% agreement with the 512-world reference, and 42.97% fewer candidate-world evaluations than fixed K8. Game-cluster bootstrap 95% regret interval [0,0]. All gates passed; this supports a separate, fresh-seed Macondo screen only after integrating the same rule into the full-search path. Projected per-world kernel timings are not production search timings. No strength/default/champion/EX-182 claim.


## M517: paired-world racing not confirmed

M517 completed five fresh pairs but one racing-treatment decision exceeded the frozen 1,200ms limit (1,244.5ms), invalidating paired strength inference. The nominal paired mean was -56.0 (t95 df4 [-283.5,+171.5]), 2/3 positive/negative; no confirmation. Treatment completed 1,338 full depth-2 trials vs 6,241 control at similar median latency. M516 racing's candidate-work advantage was against K8 only; its mean candidate-world cost exceeded fixed K4. Do not rerun unchanged or promote. Next investigate selective root-action allocation of expensive reply computation with a fresh public-state diagnostic. Defaults/champion/EX-182 unchanged.


## M518: parametric win-probability objective does not pass screen

The five-pair screen was valid: no truncations or deadline overruns; all hashes matched. Win-probability minus spread paired mean was -3.2 (t95 df4 [-136.5,+130.1]), 2/5 positive; W-D-L was 2-0-3 treatment vs 3-0-2 control. The preregistered positive-mean continuation rule failed. Treatment completed slightly more trials and was faster, but no strength benefit is supported. Close this unchanged parametric objective as a strength candidate; no pooling/promotion/default change. Next test the distinct direct empirical win/loss objective only after its own fresh-seed preregistration.


### Research dispositions M519-M524 (2026-11-13)

No champion or default changes. M519's empirical-W/L screen was valid but did not pass its continuation gate. M520-M522 did not establish root-level impact of the information-set correction; M520 was insensitive and M521/M522 missed sensitivity gates. M523 verified the Macondo timeout override on one fixed opening state only. M524 failed paired integrity (one Mitsake overrun; Macondo helper endgame panic at 1.2s), so its seed block is retired without replacement and no strength inference is valid. Next research candidate: test safe equal 3s clocks before a fresh game comparison; official EX-182 court remains unchanged.


## D-M530 - close temperature-only rack posterior; audit stronger Macondo baselines (2026-11-13)

M530 met game, exposure, replay, and runtime integrity gates, but its preregistered tau=6 calibration gate failed: game-equal Brier 0.003325 vs uniform 0.003313, bootstrap 95% tau6-uniform [-0.000039,+0.000058], 5/20 game clusters favored tau6. Close scalar temperature recalibration and do not promote any model. The result does not reject all hidden-rack modeling or establish no strategic value. A separate audit found v0.13.9 exposes inference and ML-simming bot codes that deserve verification before selecting the strongest Macondo challenge. Next H531: inspect source/config/runtime for `SIMMING_INFER_BOT` and `SIMMING_WITH_ML_EVAL_BOT`, identify any gap in the pinned local ladder inventory, then preregister a fresh matched-budget characterization against the strongest runnable bot. Keep EX-182 and champion unchanged.


## D-M531 - verify Macondo inference settings before strength challenge (2026-11-13)

Source and bounded fixed-position audit found `SIMMING_INFER_BOT` is runnable but the current helper does not expose the v0.13.9 inference leaf budget, tau, or sim-iteration settings. Its default inference timeout is 20s and is created independently of the helper's outer move context; one 1.193s response is not a hard-budget guarantee. `FAST_ML_BOT` failed due ONNX API mismatch (29 requested, 17 loaded). `SIMMING_WITH_ML_EVAL_BOT` is not a simming code in source. No strongest-opponent ranking can be claimed. Next M532: add opt-in helper controls for deterministic inference budget/settings and verify bounded behavior before preregistering fresh competitive seeds. Do not alter the ladder inventory, EX-182, champion, or defaults yet.


## 2026-11-13 - M532/M533 Macondo inference helper gates

M532 and the CGO-enabled M533 replication both failed the frozen 3.000s budgeted-call process-wall gate on a reused fixed position. Preserve the threshold and both failures. M533's copied runner emitted incorrect CGO-disabled metadata; the raw JSON stays immutable, with the deviation explained in its result report and integrity audit. No competitive seed, opponent ranking, default, champion, or EX-182 change. Require internal timing instrumentation and broader phase coverage before considering an inference strength comparison.


## 2026-11-13 - M534/M535 inference execution diagnostics

M534 showed BestPlay consumes essentially the full move context on the first diagnostic state; only about 70ms median is outside BestPlay. Context expired 9/9. M535's preregistered later state produced zero inferred racks in 9/9 and failed the >=8 gate. These results do not reveal whether rangefinder preparation failed or inference returned no support. Do not use M532/M533 as inference performance evidence, and do not create a strength panel. Next action is direct pinned-source rangefinder instrumentation. No seeds, champion, defaults, or EX-182 gate changed.


## 2026-11-13 - M536-M539 history-aware inference correction

Invalidate M532-M535 as inference-budget/posterior evidence: their CGP snapshots had no event history, so Macondo took the simming fallback. Preserve their raw records only as fallback timing. M536 direct telemetry exposed `PrepareFinder: no events`; M537 proved a GCG history can reconstruct exact public state; M538 had three serializer parity failures; M539 corrected serialization and passed all five. M539 budget10 directional LiftBits gate passed 3/5, but 15/15 decisions expired their 3s context. Treat as an opened-trace mechanism signal only. Do not change production defaults, champion, seeds or EX-182. Next investigate deadline-aware inference and use fresh unopened history for confirmation.


## 2026-11-13 - M540 inference deadline propagation

M540 froze an isolated one-line treatment deriving inference cancellation from BestPlay ctx. Exact parity passed at all deadlines. At 3s, inference stopped at 5/10 simulations and wall was 3.24s; at 6/12s all ten completed. This confirms the source-level cause of M539 overruns. It does not demonstrate stronger choices. Continue with M541 fixed 3s diagnostic on the same five opened positions; no production changes or seeds.


## 2026-11-13 - M541 bounded-inference feasibility

M541 exact parity/inference gates passed 5/5, no process timeouts, but wall feasibility failed (only 1/5 <=3.5s). Inference completed 4-7/10 mini-sims; true-leave LiftBits positive 2/5. This is mixed opened-state posterior evidence, not strength. Do not use budget10 context-bound inference as a feasible 3s policy. Next use fresh unopened game histories; any treatment must preregister stricter adaptive work allocation and a clock gate. No production change or promotion.


## 2026-11-13 - M542 collection incident

Retire seeds 20269698-20269702 without replacement. A missing source path caused the M542 freeze step to fail, but the shell continued to collection; Macondo helper exited 3221225794 after 7 partial turns on the first game. Zero terminal games, no valid frozen dataset, no strength inference. Partial JSONL/log retained. The helper binary matches M530's known-good frozen hash, so cause remains unresolved. Next action: diagnose helper/orchestrator using a non-seed fixture; enforce fail-fast sequential freeze gating before reserving a fresh block.


## 2026-11-13 - M543 helper fault isolation

Five direct non-seed launches of the frozen cgo helper all passed with identical move output (median 3.1s). This rules out general startup incompatibility for the diagnostic CGP but does not resolve M542. Raw calls completed; the runner then hit a summary-only TypeError after writing JSON. No seed, no retry. Proceed with new seed block only after pre-run hashes verify and collection launch is gated in one fail-fast process.


## 2026-11-13 - M544 fresh history collection

Seeds 20269703-20269707 spent. All five games completed; 120 turn records replayed exactly; no truncation, deadline overrun, or helper failure. This is a fresh public-history discovery cohort only; do not infer strength from the incidental panel score. Next register first-eligible state extraction and history-aware inference diagnostic. Next fresh seed 20269708.


## 2026-11-13 - M545 fresh posterior signal

On five first-eligible M544 states, context-bound RangeFinder budget10/cap3s produced positive true-leave LiftBits 5/5; all exact parity/inference gates passed, no helper timeouts. Inference completed 4-7 mini-sims. All five contexts expired; only 2/5 process walls <=3.5s. Treat as fresh but small mechanism confirmation only, not move-quality/strength evidence. Proceed with independent larger cohort and action-value test; no default/champion changes.


## 2026-11-13 - M546 collection failure

Retire seeds 20269708-20269717 without replacement. Freeze passed. Macondo v0.13.9 `endGameBest` hit context deadline and indexed an empty move list after four completed games and a partial fifth. Preregistered 10/10 collection gate failed; do not analyze partial cohort. Next fresh seed 20269718. For a new cohort, increase only Macondo decision allowance to 6s and freeze before collection; this is history data collection, not strength evaluation.


## 2026-11-13 - M547 collection robustness

Seeds 20269718-20269727 spent. At Macondo decision context6s, all ten games completed; 227 turn records exact replay; zero truncations/helper failures/Mitsake overruns. This resolves the M546 collection failure for this cohort, not a playing-strength question. Next M548 applies the predeclared first-eligible-state inference protocol to the fresh ten-game cohort.


## 2026-11-13 - M548 posterior replication failed

Independent M547 cohort yielded nine qualifying states (game 9 ineligible, skipped without replacement). Exact parity and inference ran 9/9; no process timeouts. True-leave LiftBits positive 5/9 (55.6%), below preregistered 70% gate. Context expired 9/9. M545 5/5 direction did not replicate; do not claim robust posterior utility, action quality, or strength. No tuning/production change. Next classify variability via frozen descriptors and form a new mechanism before further candidate evaluation.


## 2026-11-13 - M549 descriptive state dependence

Across 14 already evaluated states, sim_count/LiftBits Spearman rho +0.525; infer time rho -0.029; bag count +0.067; posterior support size -0.152. No thresholds or p-values. Treat only as a hypothesis lead. Run one paired 3s-vs-6s within-state diagnostic on the same nine M548 fixtures to test whether extra complete inference sims explain mixed lifts. No strength/default conclusion.


## 2026-11-13 - M550 paired inference compute

On nine opened M548 states, 6s context increased mini-sim count in 9/9 (median +4), but LiftBits improved only 5/9, failing the preregistered 7/9 gate. Positive count rose 5 to 8, while per-state changes were mixed. All contexts expired at 6s. Do not tune/promote a larger fixed inference budget or claim action strength. Next investigate posterior variance/robust aggregation or shift to other search bottlenecks; new hypothesis and held-out data required.


## 2026-11-13 - M551 posterior ensemble diagnostic

On nine opened states and 45 independent inference calls, exact parity passed and no process timed out. Five-seed mixture LiftBits were positive7/9, but exceeded M548 single-run lift only5/9, failing the registered 7/9 comparison. Signs varied across seeds in several states; median within-state lift SD recorded in M551 audit. This supports estimation noise but not ensemble policy quality. No fixed-budget/production change. Next seek action sensitivity/uncertainty-aware compute control on new held-out states.


## 2026-11-13 - M552 tactical proxy disposition

Reject the preregistered immediate defensive action-value hypothesis on opened M548 data. Exact history parity 9/9; treatment proxy better 2/9 versus required 6/9, mean delta -17.67. No production/default/champion changes. The gap is diagnostic only and not general strength evidence. Next isolate own-score contribution and opponent-reply exposure on fresh positions under a frozen state rule.


## 2026-11-13 - M553 fresh action-value replication

Independent fresh cohort replicated M552's tactical gate failure: inference treatment better than uniform control in 2/9, mean proxy delta -25.78. Own immediate score was lower by 19.44 on average and exact-rack opponent best reply higher by 6.33. Replay/frozen hash checks passed. No production/default/champion changes. Retire M552/M553 cohorts from tuning; shift research toward Mitsake's own rack-belief action-value interface.


## 2026-11-13 - M554 narrow signaling solver disposition

Retain the mixed pre-endgame signaling mechanism as a high-risk research lead, not a production change. Source position passed 27 transcript score checks and move legality; matrix equilibrium and exploitability passed. The authors' objective ignores spread and the position is constructed. EX-241's broad MCCFR response package remains rejected; do not revive it unchanged. Next audit the exact bag-empty boundary and prototype an information-set solver only for naturally arising low-bag states, with spread-valued oracle comparisons.

## 2026-11-13 - M555 matrix solver decision

Keep M555 as research infrastructure only. The exact matrix LP primitive is verified on analytic and seeded games, but no candidate payoffs are compiled from Scrabble. Do not change champion/defaults or route to another generic CFR/ISMCTS/one-bag panel. Proceed with a tiny perfect-recall Scrabble extensive-form compiler feasibility test; require independent legal-policy enumeration and real spread-valued terminal scoring.

## 2026-11-13 - M556 sequence-form compiler decision

Keep the extensive-form solver as a high-upside research candidate. M556 verifies only physical chance and information-set grouping on a legal Scrabble prefix. Before sequence-form implementation, measure exact terminal-spread oracle cost on the actual rack branches and prove leaf utilities independently. Do not reuse the published win/tie payoff matrix as if it were Mitsake spread utility; do not run a strength panel until legal-policy oracle parity passes.

## 2026-11-13 - M557/M558 continuation decision

Do not run a higher-budget repetition of the same 12-tile exact search. M557 found no completed exact tails at the approved 6-second exploration cap. M558 extracted exact score-spread values for immediate terminal plays in 24/96 states; leave 72 nonterminal values explicitly unknown. Next test payoff-interval sensitivity for the type-conditioned signaling policy. No equilibrium or promotion claim until missing values are bounded or independently evaluated.

## 2026-11-13 - M559 partial payoff disposition

M559 passed matrix feasibility but did not support the preregistered >=0.05 cross-completion policy-separation signal. Every rack's equilibrium H11 interval remained [0,1]; the partial game therefore leaves policy unidentified. The rule-derived envelope was intentionally loose (unknown spreads -130,593 to +130,290), and common completion does not certify arbitrary branchwise uncertainty. Close the constructed signaling fixture; do not spend more exact-search budget on the same 12-tile tail after M557's 0/8 at 6s. Next: audit the currently authoritative frozen Macondo baseline, actual production configuration, and recent evidence to locate a broad, measurable strength gap. No defaults/champion/EX-182 changes.


## 2026-11-13 - M561 reply proxy disposition
The max-score immediate-reply proxy is materially misaligned with Macondo SIMMING_BOT's actual score choices on this fresh cohort. Registered alternative passed: median regret 9 and lower game-cluster 95% bound for >=15-point regret 26.7%. Actual actions rank highly under static equity in secondary analysis, which motivates M562 but does not prove the equity proxy is strategically better. Keep the current max_score court, champion/defaults, and promotion gate unchanged until independent calibration and strength tests.


## 2026-11-13 - M563 rank result and M564 model selection
M563's fresh 12-second cohort showed only a +4.63 percentile-point static-equity rank shift over score (95% cluster CI +3.21 to +6.20); the registered lower-bound >5-point gate did not pass. Do not conclude max-score is a good policy model. M564 grouped CV then found that a softmax of static equity predicted the 239 actions +0.490 nats/play better than score-only softmax (cluster CI +0.290 to +0.693). It is exploratory due family selection and overlapping CV training. Proceed only to fixed-parameter independent M565 on new seeds; no implementation/default/champion/promotion changes before confirmation.


## 2026-11-13 - M565 fixed action model confirmation
The fixed static-equity softmax (temperature 4) outperformed score-only softmax (temperature 8) by +0.483 nats/play on 237 actual Macondo plays from 20 independent fresh games; game-cluster 95% CI [+0.301,+0.655], positive on 17/20 clusters. The test confirms policy-action likelihood for one pinned Macondo build at 12s, not hidden-rack quality or game strength. Next M566 tests direct rack-composition Brier against current temperature 3 and uniform. No production/default/champion/promotion change.

## 2026-11-13 - M567 disposition
The half-uniform shrinkage treatment had favorable mean Brier but its game-cluster 95% interval crossed zero on 20 fresh states. Keep it unconfirmed. M568 will use a fixed 40-game fresh cohort, same state selector, compute, treatment, and threshold; report only the independent primary result. Do not pool or tune on M567 outcomes. No production/default/champion/promotion change.

## 2026-11-13 - M568 posterior shrinkage confirmation
Independent 40-game confirmation passed: fixed half T4/half uniform improved Brier over raw T4 by 0.00025412, game-cluster 95% CI for raw delta [-0.00033817,-0.00017342]. Uniform remained better than blend by 0.00011476. Keep production posterior settings and champion unchanged. Next M569 compares this fixed blend directly with uniform on fresh data to test whether rack history adds value over the prior.

## 2026-11-13 - M569 blend versus uniform
The direct 40-game blend-vs-uniform comparison was inconclusive: mean delta -0.00005800, game-cluster 95% CI [-0.00019670,+0.00005468]. Keep the default posterior unchanged. Since M566-M569 show cohort-dependent Brier relationships, do not fit another global temperature or mixture. Next inspect preregisterable state-information descriptors and test one heterogeneity mechanism on fresh seeds; no strength inference.

## 2026-11-13 - M570 reply support
M570 found that small top-K equity reply sets omit most observed Macondo actions: K4 coverage 44.9%, K32 77.1% on M569 development traces. This is an exploratory support diagnostic, not a strength result. Do not retune EX-215 constants unchanged; pursue a tail-preserving response representation and fresh validation before equal-compute strength testing.

## 2026-11-13 - M571 collection disposition
Retire the complete M571 seed block after Macondo panicked at the late-endgame transition following six complete games. The cohort is below both minima; no metrics and no replacements. Before any new Macondo-SIMMING_BOT panel, audit the v0.13.9 endgame path and helper behavior. Preserve opponent identity and policy; do not silently substitute another bot or resume the old cohort.


## 2026-11-13 - M576-M579 deadline mechanism disposition
M576 found heterogeneous capped-search costs: response generation was >=60% of trial time in 4/8 selected states, while opponent reply generation also consumed 44-55% in the other four. M577 falsified cooperative movegen as a work-throughput improvement at 1200ms: it interrupted in all 8 states, reduced completed trials by >10% in 7/8, and improved none. Keep the feature opt-in; do not enable it as a general throughput fix. M578's first fixture failed because available plays tied. M579 then demonstrated a legal partial reply score of 6 against exhaustive max 20. Do not interpret an interrupted best-reply result as exhaustive. Next investigate propagating incomplete status and discarding incomplete reply trials or explicitly estimating them; retain EX-182 and promotion gates unchanged.


## 2026-11-13 - M579 source-audit correction and M580-M582 fallback decision
The M579 partial-reply fixture is not evidence that depth-2 search scores an incomplete best reply as complete: its caller checks the same cap, marks the trial incomplete, and substitutes the depth-1 fallback. M580's root-count proxy was invalid. M581 independently demonstrated the empty-root exchange fallback under a 1ms stress cap in 3/8 held-out states. Keep the M582 recovery opt-in: it regenerates the full legal Python root list only when cooperative interruption coincides with native returning None. Its two actual trigger cases selected exact static top; no strength evidence. The recovery does not catch partial-but-nonempty root lists. Next M583 add root-stage-specific interruption telemetry and safe complete-list fallback, then test at stress and live diagnostic budgets. Champion/default/EX-182 remain unchanged.


## 2026-11-13 - M583 root interruption control
Root-stage interruption is now distinguished from aggregate reply/response interruptions. M583 passed the paired functional screen at 1ms and 1200ms/300ms: all interrupted stress roots recovered to the exact full-list static top; reply-only live interruptions did not trigger root fallback; no overruns. Keep the cooperative feature disabled by default. Since M575 support analysis is still sealed by two timing failures, test a 400ms reserve on a fresh ten-game feasibility block before registering another 40-game support cohort.

## 2026-11-13 - M584 reserve feasibility and M585 route
A fresh ten-game cohort at a 400ms Mitsake reserve passed the strict 1200ms timing gate (122 decisions, max 959.686ms; 10/10 terminal games; 35/35 hashes; 488.38s). This is a feasibility signal only and does not isolate the cause of M575 overruns. Keep reserve settings experimental. M575 action-support hypothesis is still untested; M585 should repeat its frozen action-support estimand on fresh seeds 20270048-20270087 at 400ms, with the unchanged 24s Macondo cap and all integrity/replay gates. No outcome or strength inference.

## 2026-11-13 - M585 timing-gate failure and M586 test
The fresh 40-game 400ms-reserve cohort had one 1200ms overrun (seed 20270062; 1251.756ms maximum). Timing attributes it to a 1223.587ms native search call, with only 1.268ms root generation; the inner stage is not instrumented precisely. Do not run or interpret M585 support analysis. This falsifies zero-overrun feasibility for 400ms reserve alone on this cohort, not the support hypothesis or an overrun-rate claim. M586 tests cooperative movegen plus the already-safe complete-root fallback as a single opt-in timing mechanism on ten fresh games. Preserve M577's completed-work loss as a known tradeoff.

## 2026-11-13 - M586 cooperative deadline feasibility
With cooperative movegen enabled and the 400ms reserve, a fresh ten-game cohort had 88 movegen interruptions and zero >1200ms decisions (126 decisions, maximum 832.532ms); all 41 hashes and game-integrity gates passed in 504.07s. This supports live-clock feasibility of the opt-in path, not strength or full-cohort rare-event reliability. Keep the feature off by default; preserve M577's completed-trial cost. Proceed to M587 fresh action-support diagnostic using this exact configuration and unchanged M585 estimand; require full timing/replay integrity before analysis.

## 2026-11-13 - M587 support result and M588 breadth question
On a fresh 40-game cohort under the M586 opt-in clock configuration, E4+S4 covered +4.98 percentage points more Macondo actions than E4 alone; game-cluster CI [+2.90,+7.28]pp. This interval supports a positive difference, but the registered material criterion (lower CI >+5pp) was not met. No strength claim or promotion. The near-threshold mean motivates an independent test of whether widening score support to eight moves buys additional coverage within the 12-candidate ceiling.

## 2026-11-13 - M588 score-support breadth result
On 467 exact-replayed Macondo plays across 40 fresh games, widening score support from S4 to S8 with E4 retained increased game-equal action coverage by +4.05pp (cluster CI +2.62 to +5.48pp), passing the preregistered +2pp gate. The wider deduplicated set averaged 9.29 roots and maxed at 12; its conditional expected equity/score were lower than E4+S4. Treat this as candidate-support evidence only. Next add an opt-in E4+S8 candidate-pool mechanism, then compare it under identical wall-clock decision limits with the current E12+S12 union on a small exploratory panel before any confirmation.

## 2026-11-13 - M589 implementation and M590 screen
The new opt-in `equity4_score8` candidate pool passed focused exact-set/order/legality tests; native and Python search saw the same root IDs, panel/replay CLIs accept it, and the release build succeeds. This implements a support set with demonstrated opponent-action coverage, not a proven strategic improvement. M590 compares it with current E12+S12 on five paired fresh seeds under identical 1200ms per-decision caps and cooperative 400ms reserve. It is exploratory only; no promotion from this sample.

## 2026-11-13 - M590 invalidates first M589 gate; correction verified
M590 is invalid because treatment failed at startup with native `ValueError: equity4_score8`. The control arm was not analyzed. Retire seeds 20270178?20270182. Audit found M589 test inherited Python-mode fixture despite a Rust environment claim. Implemented Rust candidate ranking and added explicit native-path regression/parity checks; release extension rebuilt and two focused tests passed. Amend M589 correctness status; do not treat M590 as a comparison. Next fresh paired screen may use 20270183?20270187 after new preregistration/freeze. No defaults/champion/promotion change.

## 2026-11-13 - M591 exploratory result and follow-up
M591?s fresh 5-pair equal-clock screen passed integrity. Mean paired spread delta was +38.4; 3/5 pairs favored E4+S8, while both policies had identical 4?0?1 and 0.80 score rate. Treatment had fewer completed full depth-2 trials (3809 vs 5058). This is inconclusive descriptive evidence only; no default/champion change. Authorize a new independent 20-pair EX-182-court confirmation with the canonical strength metric/threshold preregistered before collection.

## 2026-11-13 - M592 paired confirmation did not confirm E4+S8
The 20-pair integrity gate passed. Primary paired delta +20.15 had game-pair bootstrap 95% CI [-25.4,+63.0], so the registered lower-bound test failed. Both arms were 11-9. Treatment completed 15,403 vs 20,418 full depth-2 trials and used less search time per decision. Do not promote or change defaults; preserve E4+S8 opt-in. Next run a bounded fixed-state instrumentation diagnostic to test root-count/compute-utilization explanations; do not repeat M592 unchanged.

## 2026-11-13 - M593 validated candidate-aware E4+S8 allocation
The opt-in `equity4_score8_budget96` mode preserved E4+S8 root ranking and increased completed full depth-2 trials by 21.16% over fixed-8 in a 5-game-per-arm screen, passing the preregistered mechanism gate at equal max clock. No strength inference from the screen. Proceed to independent 20-pair exploration confirmation; keep feature and defaults unchanged pending results and the separate official court.

## 2026-11-14 - M594 paired gates inconclusive; run exact-court follow-up
M594 passed integrity but neither paired comparison cleared zero: adaptive-control +16.45 [?17.75,+49.50]; adaptive-fixed +29.80 [?45.35,+91.25]. Adaptive absolute spread was +50.90 [4.29,97.51] on the exploration timing setup, which is not an official EX-182 result. This promising but nonconfirmatory absolute signal warrants a new fresh-seed exact-court test. No rung/default/champion change yet.

## 2026-11-14 - M595 official rung gate passed; champion retained
M595 passed integrity on 20 fresh paired EX-182 seeds. Adaptive E4+S8 scored +58.4 (95% CI [+11.33,+105.47], W?L 12?8), meeting the registered absolute significant-win criterion; record rung 13 CLEARED for this tested package. The current union control also passed (+85.25 [24.36,146.14], 13?7). Paired mean treatment-control was -26.85, but that contrast was descriptive and had no preregistered comparative CI/adoption bar. Preserve current champion/defaults; next run a fresh, preregistered paired superiority test before any adoption review. Full interpretation: M595 results and amendment.

## 2026-11-14 - M596 relative comparison disposition
M596 integrity passed, but adaptive E4+S8 did not meet the preregistered comparative superiority rule: paired delta -40.30, t95 df=19 [-92.39,+11.79]. This interval is inconclusive, not evidence of statistically supported harm. No champion/default change; retain M595's rung clear for its tested package. Close unchanged E4+S8 adoption claim and next isolate root-shortlist displacement from compute allocation on fresh positions before any new panel.


## M597 mechanism screen disposition (2026-11-14)
M597 passed its registered work-use gates on fresh seeds 20270273-20270277: cap-fill vs fixed96 produced 308.22 vs 94.78 full trials/search decision (+225.2%), +53.7% mean search time, and median root visit range 1. Corrected integrity passed after a documented analyzer predicate fix; frozen implementation and inputs were unchanged. Capfill-minus-union was +84.0 across five pairs, 5/5 positive, descriptive only. Each of 57 cap-hit records had one accounted in-flight fallback; actual native call timing and overruns are archived. Proceed to fresh M598 paired EX-182 relative confirmation; no strength claim or default change from M597.


## M598 cap-fill relative confirmation (2026-11-14)
Integrity passed on 20 fresh paired EX-182 seeds. Capfill minus union averaged +32.40 with paired t95 df=19 [-39.57,+104.37], 11 positive/8 negative/1 tie; relative gate inconclusive. Capfill passed its absolute rung criterion (+95.45, 95% CI [+38.84,+152.06], W/D/L 15/1/4); union also passed absolutely (+63.05 [+4.73,+121.37], 12/0/8). No comparative adoption evidence or default change. Capfill used 42.27s exact-endgame work vs 0.89s for control; one full decision reached 29.4s because the fixed endgame solver completed 30.7s across four solves. Timing/compute is archived, not filtered. Next run the preregistered five-pair cross-opponent screen vs `macondo-level5-prob`; no M598 pooling.


## M600 union-root cap-fill mechanism and M601 confirmation (2026-11-14)
M600 integrity passed on five fresh pairs. The treatment kept union root support/order and increased full trials per decision 3.445x and rollout time 24.6%; median root-visit range was 1. Paired spread delta -18.4 was descriptive only, and the five-pair harm stop did not trigger. Mechanism gates pass; no strength claim. M601 reserves fresh seeds 20270308-20270327 for independent 20-pair EX-182 paired t95 confirmation; require mean >=+8 and lower endpoint >0. Freeze verified; panel pending. No default/champion change.

## M602 full-support softmax reply disposition (2026-11-14)
M602 passed frozen integrity on five fresh EX-182 pairs. The preregistered harmfulness boundary triggered: all five treatment-control pair spreads were negative (-86,-14,-30,-58,-44), mean -46.4. Treat this as a descriptive stop for the exact `softmax(static_equity/4)` full-support policy, not general strength evidence. It also doubled rollout time (1822.6 vs 910.0ms/decision), completed fewer full trials (68.49 vs 113.89 per decision), and reached a 20.67s full decision. Retire this candidate unchanged; preserve implementation as opt-in research artifact. Do not change champion/default or repeat on fresh seeds. Next isolate response-model calibration from full-support compute cost on controlled reply sets before considering another panel.

## M603 streaming softmax reply sampler (2026-11-14)
The native online weighted reservoir passed legal-support, seeded repeatability, no-play, and 100,000-draw T4 probability checks (TV <=0.02). On 12 fixed board/rack fixtures (127?4,211 legal replies), all position medians improved and retained replies fell from N to one. However, the frozen harness's median of per-position ratios was 0.7765, missing the required <=0.75 runtime ratio. Pooled sample medians show 25.05% reduction but are secondary and do not replace the frozen rule. Keep the mode opt-in; no game panel or strength inference. Full Python suite had one task-key-format failure (`M603` vs `M-603`), corrected and rerun green; the initial full Rust run lacked `PYTHONHOME` and could not import `encodings`; rerunning with `PYTHONHOME` set to `sys.base_prefix` passed all 84 tests. Next evaluate hidden-rack-conditioned action prediction offline before another competitive experiment.

## M604 hidden-rack predictive likelihood pilot (2026-11-14)
M604 replayed 40 reused M569 games, froze 40 predictive states before target scoring, and scored 38 target plays. Posterior-mixture minus uniform-mixture log likelihood was -1.136 nats/play, game-cluster CI [-108.096,+90.517], inconclusive. Both 64-rack mixtures assigned nonzero probability to only 42.1% of target actions; posterior mean ESS 21.54 and mean inference time 345.8ms. The registered support criterion failed, so this does not reject or confirm history-conditioned inference. No strength panel/default change. Next diagnose particle support with controlled alternatives and fresh held-out data.

## 2026-11-14 - M605/M606/M607/M608 inference line disposition
M605 fresh resample-move failed support/runtime (28.6% action support; 526.3ms median; 0/35 full updates). M606 verified isolated budget controls, but none of budgets 1/5/10 met the 3s context; its first history-free probe remains invalid for inference. M607 rejected budget 3 (positive LiftBits 1/5, 3/5 under 2.25s); budget 2 was a development signal only. M608 used 19 fresh eligible states after excluding the debug-exposed target, but Phase A/B exact replay failed (move 14/19, details 8/19) and cost feasibility was 15/19 vs 16 required. Its second-call mean LiftBits -0.1167 (95% game-cluster bootstrap [-0.4709,+0.1694]) is not a valid estimate of the frozen Phase A predictor. Do not rescore these opened labels or claim rack-prediction harm/benefit. Preserve artifacts; no production/champion change. M604 already uses normalized `softmax(static_equity/4)` action likelihood to update rack hypotheses; do not repeat it. M609/M610 tested four opened development fixtures: inference diagnostics and true-leave scores matched 3/3 repeated calls per fixture, while some deadline-limited moves/details changed. The original move repeatability counts were invalid due a field-path bug; corrected raw-row audit is archived. Next preregister fresh held-out prediction with inference-specific parity and scoring gates, separating move-search variance. No production/champion change.

## 2026-11-14 - M611 budget-2 rack prediction disposition
The first reserved block (20270453-20270472) was retired before game results after global Python loaded a stale native extension. Retry1 on fresh seeds 20270473-20270492 passed collection/history/rack-truth integrity (20 games, 515 turn rows, 20 eligible groups). Three label-blind and three labelled calls per state passed inference-specific parity and true-leave score repeatability on all groups. Compute feasibility was 17/20, meeting 16/20. Mean group LiftBits was +0.0191, game-cluster 95% bootstrap CI [-0.1556,+0.2001]; predictive gate did not pass. This is inconclusive, not a supported benefit or harm. No defaults/champion/promotion change. Family: belief state/rack inference, streak 4 including M605/M607/M608/M611; M606 and M609/M610 are infrastructure diagnostics and do not reset/advance it. Per RESEARCH-DIVERSITY-POLICY, choose next from another family. The recorded three-family slate selects root candidate generation/action support for M612; see `M-612_research_diversity_slate.md`.

## 2026-11-14 - M612 descriptor-cell root support disposition
M612?s corrected complete-cohort analysis included all 237 uniquely replayed Macondo plays; the original 235-position output omitted two <=12-branch states and remains preserved as invalid. The fixed 12-slot score/leave-swing cell selector retained top equity with zero one-ply regret and passed runtime (20.79ms vs E4+S8 24.86ms), but action coverage was 32.49% vs 53.59%; game-equal delta -21.57pp, 95% cluster bootstrap CI [-27.05,-16.39]pp. The preregistered +2pp/lower-bound gate failed decisively. Retire this exact map; no strength inference, tuning on M565, or default/champion change. Family: root candidate generation/action support, streak 1. Next route is a materially distinct search-structure/endgame diagnostic; M613 is not yet preregistered. See M612 result report and diversity slate.

## 2026-11-14 - M613 preregistration: stream move generation through exact cutoffs
M613 tests whether full legal-move materialization before recursion is an avoidable cost in exact alpha-beta. Code audit found full `generate_plays_all` + Vec/ordering at every node; only afterward can alpha-beta cut off. M557 retry1's 12-tile bag-empty tails completed 0/8 at 6s. M421/M422 deadline cancellation and M431/M475 incumbent/PVS are distinct; M577's cooperative cancellation tested rollout work, not logically safe search cutoffs. Freeze arms A full-list/history order, B full-list/GADDAG emission order, C streamed GADDAG emission with traversal aborted only once alpha>=beta is established. Use two repetitions on all eight already-open M557 branches and deterministic small exact-oracle fixtures; no fresh seeds, strength inference, or defaults. Family: search structure/endgame solving. Inputs and relevant Rust sources were frozen before implementation in `M-613_inputs_freeze.json`.

## 2026-11-14 - M613 streaming exact-search disposition

The frozen 48-call M613 cohort and all 8 M557 retry1 development states were run as preregistered. Rust correctness suite passed 86/86; streamed full move identities/order matched the materialized generator and all three exact-search arms matched the small-fixture oracle root value. C generated 2,070,622 actions vs B's 3,190,706 (-35.10%), satisfying the action-count mechanism criterion, and recorded 361,020 streamed cutoff nodes. However, A/B/C completed 0/16 exact roots each at 6s; C expanded 839,675 nodes vs B 748,782. The completed-branch timing condition is unevaluable, and deadline-capped medians are not a timing pass. Treat the result as a promising action-generation mechanism with exact-search feasibility unconfirmed; no strength/default/champion inference. Preserve all M557/M613 positions as opened and do not retune on them. Search structure/endgame family streak is 1. The post-M613 three-family slate selects a fresh-state tactical-ordering diagnostic for M614; after that second consecutive Search-family experiment, route the next substantive experiment to a different family. See the result report, implementation freeze, raw rows, and post-disposition slate.

## 2026-11-14 - M614 TT-action ordering preregistered; fresh cohort frozen

M614 is preregistered in Search structure/endgame solving (family streak 2). A primary-source audit of Macondo v0.13.9 found its exact solver promotes a transposition hash move; its alternate MAGPIE-derived ordering is documented in source as using more nodes on two wide positions, which argues against blindly importing score/conservation heuristics. No code was copied. The selected M614 mechanism stores and promotes a validated best action on transposition revisits, with no move pruning.

The predeclared 61410001-61410256 local greedy-self-play seed range produced 8 development and 8 held-out NWL23 positions in 37.064s after 17 seeds. All states have empty bags, 8-12 rack tiles and at least 20 legal plays; Python/Rust legal move identities match exactly on all 16. Position/source hashes are frozen before treatment implementation; no exact-search arm outcomes have been opened. M614 may now implement and test the TT-action path. It uses no competitive panel seeds. At disposition, Search family streak will be 2, so route the next substantive experiment to a different family.


## 2026-11-14 - M614 TT-action-ordering disposition

M614's pre-result treatment freeze matched all 15 hashes. Rust correctness suite passed 86/86, including exact-oracle parity on a small fixture. On the frozen 8-state development cohort, A and B each completed 2/16 calls; among 14 paired incomplete calls, median nodes were 35,233 (A) and 33,971.5 (B), ratio 0.9642. Median elapsed ratio was 1.000003. B made 631 legal cached-action promotions. The registered gate required +2 completions or at least 1.15x median nodes, with runtime <=1.10x; it failed. The action cache operated, but useful fixed-budget throughput was not demonstrated. Held-out searches remain unopened and must not be run; development states are retired. No strength/default/champion change. Search family streak is 2. The required slate selected M615 in the Data/opponent-characterization family.

## 2026-11-14 - M615 preregistration

The M614 post-disposition slate compared three families and selected an offline Bayesian reply-policy mixture. M615 uses frozen equal-prior archetypes softmax(score/8), softmax(static_equity/4), and softmax(static_equity/8), updates posterior type weights after each prior Macondo play within a game, and scores its predictive mixture against fixed T4. M565 supplies evidence for T4 as a fixed baseline; M602's full-support reply policy harm stop motivates no rollout integration at this stage. The 20-game dev block 20270493-20270512 is reserved; 20 confirmation seeds 20270513-20270532 are conditional on dev passing. Thresholds, replay integrity, and source provenance are in the preregistration. No strength claim or default/champion change.


## 2026-11-14 - M615 Bayesian reply-type disposition

The frozen M615 development panel passed integrity: 20 complete games, 245 uniquely replayed legal plays, 12 exchanges excluded, and zero search-rack leaks; all 24 source/runtime hashes matched. The equal-prior within-game mixture's gain over fixed T4 was +0.00979 nats/play, game-cluster bootstrap 95% CI [-0.05568,+0.09683], missing the +0.02 development advancement point. Confirmation seeds 20270513-20270532 were not collected and are retired unused. Do not tune on these games. This is action prediction only. Data/opponent-characterization family streak is 1.

## 2026-11-14 - M616 preregistered

The post-M615 three-family slate selected Evaluation/utility. M616 compares the existing empirical win/draw/loss rollout objective with expected spread under identical EX-182 root pool, search, and compute settings. Fresh paired seeds 20270533-20270552 are reserved. Relative advancement requires mean paired spread >=+8 and a two-sided paired t 95% lower bound >0; W/D/L is descriptive. No default/champion changes are authorized. Runner/freeze pending.

## 2026-11-14 - M616 disposition and protocol deviation

M616 completed both frozen 20-game arms on seeds 20270533-20270552 with zero truncations; the registered analyzer passed seed, configuration, hash, and rack-telemetry integrity. Paired B-A spread was -23.45, paired t95 [-73.71,+26.81], missing the registered +8 and lower-bound>0 gate. B recorded 14-0-6 vs A's 13-0-7, descriptive only; completed trial counts were 27,005 vs 27,007. The collector streamed A's per-game spreads and aggregate before B finished, violating the preregistered no-inspection rule. No treatment settings or execution decisions changed, but classify all comparison results as exploratory and non-confirmatory. Preserve the frozen preregistration; record the deviation separately. No tuning, confirmation, objective/default/champion change. Evaluation/utility family streak is 1. The post-disposition slate selects M617 for an exact finite information-set strategy-fusion diagnostic. See M616 results, deviation amendment, and post-disposition slate.

## 2026-11-14 - M617 abstract strategy-fusion fixture

The preregistered exact finite fixture confirmed the mathematical strategy-fusion mechanism: independent per-determinization action selection assigns root X value 1 and chooses it over SAFE=3/4, while a single action constrained to the shared information set assigns X=1/2 and chooses SAFE. The script's exact fractions matched the hand calculation. This is only an abstract mechanism check; it does not show the current two-ply Mitsake search is defective or establish strength impact. Search-structure/imperfect-information family streak is 1. Next audit a legal Scrabble pre-endgame mapping and whether a proposed deeper horizon can reach the hidden-state-dependent future action. No engine/default/champion change.

## 2026-11-14 - M618 legal Scrabble information audit

The registered NWL23 greedy self-play seed 61810001 reached an exact-eligible public state at turn 24. The bag was empty; the one unseen tile exactly matched the opponent's one-tile rack, leaving one feasible rack multiset. Public-view reconstruction matched board, racks, scores, and turn. The production Python exact solver and the independent unpruned oracle both selected LITU with root-relative score difference -146. A source audit found exact endgame solving is restricted to bag-empty views, where tile tracking resolves the rack, while standard depth-2 evaluates each root candidate across sampled racks and selects the opponent reply from its sampled rack and the own counter from the own rack/public board. This does not evidence strategy fusion in these paths; it does not cover hypothetical deeper search with a nonempty bag. Search family streak is 2. The M618 post-disposition slate selects M619 in Other: adversarial legal-position discovery. No production/default/champion change.


## 2026-11-14 - M619 adversarial-position discovery disposition

The corrected, pre-frozen NWL23 collector completed all 48 fresh diagnostic seeds in 118.603 seconds but captured zero eligible states. The registered development discovery gate failed before any baseline action or independent oracle call; held-out outcome analysis remained sealed. Classify this as state-generation/stratum feasibility failure, not evidence about policy quality. The 61910001-61910048 block is spent; do not rerun unchanged. No move-quality, strength, default, champion, benchmark, or promotion inference. M619 is the first consecutive Other-family experiment. The post-disposition slate selects M620 in Compute allocation / metareasoning, beginning with an audit of dependence-aware root-trial confidence calibration. See M619 result report and slate.


## 2026-11-14 - M620 move-stability null calibration

M620 source-audited the opt-in 12-arm, 64-trial `move_stability` court and compared its repeated nominal 1.96-SE stop rule with equal-mean bounded IID null arms. The first simulator used first-on-tie behavior while Rust uses last-on-tie; preserve the initial output as invalid. After a documented repair, 100,000 runs/law yielded false-superiority rates 0.800% for Rademacher and 0.217% for bounded skew; Wilson upper bounds were 0.857% and 0.248%. Both meet the registered <=5% no-material-failure criterion, but corrected same-seed results are exploratory because repair followed initial outcome inspection. This does not measure power, real return assumptions, or strength. No production change. The M620 post-disposition slate selects M621 in Other: diversified policy-portfolio/QD state generation to address M619's empty greedy-state stratum.


## 2026-11-14 - M621 policy-portfolio state discovery disposition

The frozen 64-seed NWL23 run used four fixed self-play policies and completed in 111.961 seconds. It retained 8 development and 8 held-out states across four rack/branching cells per split; the read-only integrity audit passed on all 16. Four development states with <=32 legal plays were submitted to the independent unpruned oracle, and all hit the registered 30,000-call cap. No exact values/regrets were produced; held-out action/oracle outcomes remain sealed. The portfolio changed state coverage relative to M619, while oracle compute is now the bottleneck. No move-quality, strength, default, champion, or promotion inference. Other-family streak is 1. M621's slate selects M622 in Search structure/endgame solving, using only open development states and a distinct bounded exact-reference method.

## 2026-11-14 - M622 MTD(f) bounded search disposition

Small exhaustive Rust fixtures passed for maximizing/minimizing root polarity and a forced terminal pass. On four already-open M621 development states, full-window alpha-beta completed 6/8 calls and MTD(f) 4/8 under equal 6s budgets. Actions were legal and completed values agreed; treatment completion delta -2 failed the registered +2 gate. Position-level throughput varied: MTD(f) expanded more work on one completed state and slightly less on another. This rejects the registered useful-throughput claim on this cohort, not MTD(f) generally. No M621 held-out outcomes opened; no production/default/champion change. Search-family streak is 1. M622 slate selects a protocol-clean M616 objective replication in Evaluation/utility on fresh seeds.

## 2026-11-14 - M623 clean empirical-win objective replication

The fresh 20-pair EX-182 panel completed in 2,218.995 seconds with output isolation and full integrity pass. Empirical W/D/L minus spread paired spread was +37.45, t95 df19 [-12.61,+87.51]; the preregistered +8/positive-lower-bound gate was inconclusive. Treatment W/D/L was 12-1-7 vs 9-0-11, descriptive only. M616 remains exploratory and is not pooled. No default/champion/official benchmark change. Evaluation/utility family streak is 1; use a three-family slate for M624.

## 2026-11-14 - M624 move-stability power/savings disposition

The source audit found sequential fresh rack/RNG draws and no deliberate cross-root common-random-number pairing; the proposed dependence stress was not documented as a live assumption. Before preregistration, the experiment was redirected to source-matched power and compute savings under bounded IID alternatives. Preflight passed; 100,000 replicates ran at each gap. The usefulness gate passed only at Δ=1.0. At Δ=.25, conditional early-stop wrong-leader rate was 7.185% (Wilson 95% [6.494%,7.944%]) and stop rate was 4.885%; at Δ=.5, stop rate was 53.576%, but mean samples/arm 52.373 missed the <=48 criterion. This identifies a synthetic small-gap error concern and weak medium-gap savings; it does not establish real Scrabble error or strength. No production changes. Compute-family streak is 1. M624's slate selects M625 to test a look-adjusted bounded confidence rule in simulation only.

## 2026-11-14 - M625 look-adjusted Hoeffding disposition

The M625 simultaneous finite-horizon Hoeffding certificate used alpha=.025 over 12 arms and 13 looks. Its union-bound algebra and fixtures passed, but it stopped zero times in 100,000 replicates at each of Δ=.25,.50,1.00; the usefulness gate failed. The current M624 rule on the fresh comparator streams repeated low small-gap stop/error, modest medium-gap work savings, and strong large-gap savings. No production changes or strength inference. Compute-family streak is 2, so the next task must differ. The M625 slate selects M626 in Evaluation/utility: a fresh independent 100-pair objective replication under stricter 99% research evidence, with no pooling of M616/M623 outcomes.

## 2026-11-14 - M626 empirical W/D/L objective replication

The output-isolated 100-pair M626 panel passed its frozen integrity checks and completed in 6,155.93 seconds. Empirical W/D/L minus spread had paired mean -8.46 and t99% df99 CI [-38.46,+21.54], so the +8/positive-lower-bound gate failed and the result remains inconclusive. Treatment W/D/L was 73-0-27 vs control 79-0-21; secondary only. Do not pool M616/M623/M626, tune on these seeds, or change defaults/champion. M626 followed the preregistered 12-second helper timeout; M616/M623 runner copies set 24 seconds despite the preregistrations specifying 12, so exact runtime replication is not claimed. Evaluation family streak is 1. M626's three-family slate routes M627 to a Search structure diagnostic of legal hidden-rack action consistency with a bounded exact oracle; keep M621 held-out data sealed.

## 2026-11-14 - M627 routing correction before preregistration

The first M626 post-disposition slate selected a current-path information-set/strategy-fusion fixture. A source-history audit found this repeats closed evidence: M618 documents fixed-root depth-2 action consistency, and M520-M522 found zero root-action reversals in earlier exact fixtures. Generic common-random-number pairing is also covered by EX-016, M479-M481, and EX-220, with no supported broad benefit. Withdraw these candidates before preregistration. M627 remains unrouted until a new slate compares at least three distinct, genuinely open mechanism families. No held-out data opened and no new outcomes collected.

## 2026-11-14 - M627 Quackle cross-engine feasibility disposition

Exact NWL23 membership and scored/legal adapter smokes passed, but the preregistered 2-second total decision clock failed: four of four fresh smoke games with the isolated Quackle endgame/pre-endgame dispatch patch exceeded the 2.1-second wall tolerance (maximum 3.7165 seconds). Quackle move generation and simulator chunks are not fully preemptible. Stop before panel collection. Reserved seeds 20270673-20270692 are unused and retired; no strength outcomes or promotion evidence. The work was protocol feasibility only, so Evaluation/utility family streak remains 1. Do not retest at a changed clock. M628 slate selects a new shared-public-history search mechanism discovery; preregister before implementation. Keep M621 held-out data sealed.

## 2026-11-14 - M628 shared-history diagnostic disposition

Frozen M628 held-out collection completed with 20/20 seeds. Three seeds produced eligible common-history groups (registered sensitivity minimum: 10); three seeds timed out. Among the three groups, two had divergent worldwise best actions, with exact gaps 1.5 and 4.375 points, and one had gap 0. The sensitivity gate failed, so the material mechanism claim is inconclusive and the preregistered falsification condition does not apply. Independent value-matrix recomputation and freeze/input integrity passed. Development and held-out artifacts remain immutable; do not tune or rerun these seeds. M628 tested Search structure/endgame solving and advances that family streak to 1. No strength inference, production/default/champion change, or official ladder result. The new slate selects M629 action-conditioned rack posterior in the Belief state family; see M-628_post_disposition_research_slate.md. No M621 held-out data were accessed.

## 2026-11-14 - M629 action-conditioned rack posterior development disposition

The frozen 20-game Macondo NWL23 development collection completed with zero truncations and 513 turn rows. Seed-based replay, legal move checks, tile conservation, Macondo rack-label parity, and the no-search-rack telemetry boundary passed. Only 6 eligible six-tile plays occurred across 4 games, below the preregistered 50-play/15-game minimum. Classify M629 as cohort infeasible and do not collect conditional confirmation seeds 20270753-20270772; retire them unused. The six-play mean log-score gain (-0.7739 nats/play; four-game bootstrap 95% [-2.1450,-0.0406]) is descriptive and cannot reject or support the posterior hypothesis. The scorer's combined status label is FAIL_DO_NOT_COLLECT_CONFIRMATION; the registered reason is the feasibility minimum, not a sufficiently powered predictive test. No strength inference, default/champion change, or M621 held-out access. M629 was Belief state/rack inference (streak 1). See M-629_action_conditioned_rack_posterior_results.md.

## 2026-11-14 - M630 research-family routing

The M629 post-disposition slate compared a quality-diverse root candidate portfolio, a broader two-tile rack posterior, and action-conditioned shared-history worlds. Select Root candidate generation/action support: M628's analyzed roots had 80-142 legal actions, while the tested package uses a 12-candidate support, making candidate omission a direct search bottleneck. MAP-Elites behavior-cell elites are an unverified transfer to Scrabble moves. Before preregistration, audit the current candidate implementation, move descriptors, existing regret/reference experiments, and compute accounting. Use fresh positions only; do not reuse M628/M629 positions or opened values. M629 was Belief-state family streak 1; M630 changes family.

## 2026-11-14 - M630 provisional selection withdrawn before preregistration

The M629 slate provisionally selected a quality-diverse root candidate portfolio. Before preregistration or seed reservation, the audit found this repeats the implemented EX-262 `strategic_action_abstraction`: fourfold equity/score discovery, fixed action descriptors, top-equity/top-score anchors, and greedy max-min-distance representatives. EX-262 was inconclusive/no adoption (treatment-control -42.60 spread, approximate 95% CI [-109.6,+24.4]) and failed compute matching (7,074.7 ms treatment vs 5,494.4 ms control). Do not retune or relabel it on its opened seeds. The provisional choice is withdrawn; no M630 code, data, or seeds were used. A fresh slate selects score-margin-conditioned tail utility in Evaluation/utility; audit M626 and preregister its exact formula before implementation. See M-630_reselection_after_EX262_audit.md.

## 2026-11-15 - M635 collection failure and M636/M637 route

M635 stopped during seed 20270897 after 14 complete games when the pinned Macondo v0.13.9 helper exceeded its 12-second context and panicked in `endGameBest`. The fixed seed block 20270883-20270922 is retired; the predictor and scorer did not run. The phase-likelihood rack-posterior hypothesis remains unadjudicated, with no strength inference.

The M636 three-family slate selected pilot-adaptive common-random-number root sampling in Compute allocation. Its first frozen seed block was retired after a cell-key aggregation defect before raw outcomes were analyzed. A correction amendment and fresh freeze authorized only seeds 6360010-6360018. On nine synthetic covariance/gap cells (100,000 replicates each), positive-covariance simple regret fell 54.39%-60.42%, and the registered zero/adverse safety gate passed. A post-analysis breakdown found that adverse coupling increased runner-up errors but reduced lower-ranked-action errors. M636 is a synthetic mechanism result only; no engine or champion change.

The M637 slate selects an exact legal-state paired-world covariance and marginal audit before native search integration. Compute-allocation streak is 2 after M637; the following substantive hypothesis must change family. See M635/M636 result reports and M637 slate/preregistration.
## 2026-11-15 - M637 cohort infeasibility and M638 route

M637's frozen local self-play block completed all 32 games in 61.08 seconds, but its 4-12-legal-play, nonempty-bag state selector retained zero states. The protocol stopped before any sampled racks, native values, or covariance calculations. Public-only artifact and implementation hash audit passed 5/5. Retire local seeds 63710001-63710032 and all derived diagnostic seeds; do not relax the selector on these games. The M636 covariance-transfer question remains open. Compute-allocation family streak is 2.

The required M638 diversity slate compared a belief-state posterior test, public-history multi-ply search, and quality-diverse root support. It selects a fresh early high-phase rack-posterior diagnostic because M632 confirmed T6 action prediction and M634 had 20/20 high-phase availability, while M635's helper panic occurred in a late endgame before prediction. M638 preregisters 40 new Macondo seeds (20270923-20270962), a strict 16-ply limit, first eligible high-bag state per game, >=30 groups before prediction, T3 vs T6, label-blind prediction freeze, and unchanged posterior/Brier/compute/calibration settings. Any helper failure retires the full block. This is predictive evidence only, not strength evidence.
## 2026-11-15 - M638 high-phase posterior disposition; M639 route

M638 completed all 40 preregistered Macondo v0.13.9 games at the 16-ply cap in 760.01 seconds. Public replay passed 640/640 rows and the label-blind selector found 39 eligible game groups. After the prediction freeze, rack-label replay passed. Fixed T6 improved high-phase rack-composition Brier over T3 by 0.00023637 (game-cluster 95% bootstrap CI [-0.00034647,-0.00013222]); the registered compute and uniform-reference guardrails passed. This establishes only early high-phase predictive benefit on this cohort; no move-strength, champion, default, or EX-182 claim. Retire seeds 20270923-20270962; next fresh Macondo seed is 20270963. Belief-family streak is 1.

The three-family M639 slate selects phase-aware posterior integration in depth-2 search. M639 must test the prediction-to-decision link on fresh paired EX-182 seeds; it compares phase-gated T6 with T3 under identical inference settings and a matched total decision clock. The public bag before the observed action and current bag boundary must match M638. Keep treatment opt-in. No M638 labels/outcomes may tune the treatment, and no promotion follows without the existing champion gates. After M639, the next substantive family must differ and be selected from a three-family slate.


## 2026-11-15 - M639 collection cap and M640 route

M639 control ran for the full 7,200.36-second cap and produced eight terminal games plus one partial game, 203 turns total. The collector wrote INCOMPLETE with no complete-arm hashes; treatment never launched. Preserve the control turn stream (SHA-256 7b6459a1fbb507fe4ec7b61ab389172d8673e8783a77aa6f8cfd8608d675c197) and do not score it. Retire seeds 20270963-20270982. The registered 1,200-second Macondo context/full-game workload is infeasible within this cap; this is not evidence for or against the Belief hypothesis. The Belief-family streak reaches 2. No default, champion, benchmark definition, or promotion gate changed.

The required three-family slate is M-640_post_M639_research_slate.md. It compares opponent action-likelihood modeling, compute allocation, and shared-history search, then selects M640 in Data/opponent characterization: test a fixed mixture of equity-softmax and score-softmax action likelihoods on fresh, game-disjoint bounded trajectories. First audit that the pinned Macondo interface provides the legal alternatives and values needed for both terms. No M640 code or seeds are reserved. Next seed: 20270983.
## 2026-11-15 - M640 final disposition

M640 tested the leave-value coefficient in Macondo NWL23 high-bag action likelihood (primary family: Data/opponent characterization; family streak 1). Development selected gamma=1.25 and passed held-out validation at +0.046775 nats/play (game-cluster 95% CI [+0.005308,+0.095720]). Independent confirmation on 149 eligible plays from 20 games returned +0.023693 nats/play (95% CI [-0.011389,+0.062826]); the lower-bound advancement criterion failed, while the upper endpoint remained above zero. Record `INCONCLUSIVE_OR_INFEASIBLE`, not confirmation or falsification. Integrity checks passed, but this is action prediction only and does not establish rack inference or strength. Retire seeds 20270983-20271062; next fresh Macondo seed is 20271063. No refit, replacement seeds, default, champion, EX-182, or promotion change. M615's policy mixture remains a distinct prior negative and was not retuned. M641 must be selected from a documented slate of at least three distinct mechanism families; Data family streak is 1. See `M-640_development_results.md` and `M-640_confirmation_results.md`.
## 2026-11-15 - M641 preregistration and family route

M641 is a fixed-coefficient independent replication in Data/opponent characterization (consecutive family streak 2). The required three-family slate compared (A) independent fixed-gamma action-likelihood replication, (B) legal-root transfer of M636 pilot-adaptive paired-world sampling after M637's empty cohort, and (C) information-set search inspired by Cowling, Powley & Whitehouse (2012) and Silver & Veness (2010). Choose A because M640's positive confirmation mean passed the registered point gate but its interval crossed zero; 80 wholly fresh games offer direct information without fitting or tuning. Freeze gamma=1.25, temperature 6, scoring/integrity rules, and original predictive gates. Reserve seeds 20271063-20271142; no M640 samples are pooled. M641 cannot support a playing-strength claim. After disposition, M642 must use a different primary family. See M641 slate, preregistration, and seed ledger.
## 2026-11-15 - M641 disposition and M642 diversity route

M641's 80-game fixed-gamma replication passed all registered prediction gates: 587 eligible high-bag choices across 80 game groups; equal-game gain +0.0261285 nats/play; 95% game-cluster bootstrap interval [+0.0013284,+0.0530578]. All 1,280 turn rows replayed; 53 exchanges were legal; zero search-rack leaks; KLv2 leave identity passed. Collection completed in 1,437.28s. The independent predictive replication is confirmed for this registered Macondo/NWL23 population only. Do not pool it with M640, refit on it, infer rack-posterior or strength benefit, or change production/champion/EX-182. Retire seeds 20271063-20271142; next fresh seed 20271143. M640 and M641 form a Data-family streak of 2. The post-M641 slate compares Belief-state posterior transfer, real-root compute allocation, and information-set search, then selects Belief-state to test gamma=1.25 action-likelihood transfer to rack composition on fresh data. The M641 raw games are not an M642 input. See M641 results and M642 slate.

## 2026-11-16 - M669 disposition and M670 route

M669's frozen symbolic QD winner reduced exact root-action regret versus static equity by 2.943 points on 87 held-out local bag-empty NWL23 groups (95% game-cluster bootstrap CI [1.816,4.207]); QD regret was 1.943, static equity 4.885. The single-objective GP control was slightly better at 1.874, so QD superiority is not established. The preregistered diagnostic advancement gate passed, but the task does not establish Macondo strength or production value. M669 held-out data are closed to tuning. No default/champion/EX-182 change. Evaluation family streak is 1. A three-family slate selects M670 in Search structure/endgame solving: test the frozen M669 ranker as a fallback for bounded exact solves that time out before any root action completes. Require fresh reachable states and a preregistered realistic-timeout/exact-oracle feasibility gate. See M669 disposition and post-disposition slate.


## 2026-11-16 - M670 feasibility disposition

M670's preregistered development feasibility stage completed on 87 positions. Both 1,200ms arms had no completed root action on 34 positions, but only 11 exact root references completed within the 60-second cap; the minimum was 25. Close as `TIMEOUT_ORACLE_OVERLAP_INFEASIBLE`. No held-out labels were generated or read, and fallback regret remains untested. Keep the test-only implementation and frozen artifacts; do not change the rack range, reference cap, or seed block. Search/endgame is the current substantive family, streak 1. A fresh three-family slate is required before the next hypothesis. No champion/default/EX-182 change.


## 2026-11-16 - Post-M670 slate selects M671

The required three-family slate compared a direct root-support adoption test, sequential public-action rack belief, and nonempty-bag information-set search. Select M671: compare M595 E4+S8 settings, as implemented in current sources, against the actual registered production champion at a common 1,200ms maximum decision budget on fresh paired seeds. This is an exploration/adoption diagnostic, not formal EX-182, because the control differs from frozen `equity_score_union`. M595 established absolute rung clearance; M596 compared against `equity_score_union`, not the registered champion, and was inconclusive. The new test must be independently preregistered and frozen, follow the existing relative adoption criteria, and preserve the champion unless the registered review approves a pass. No previous candidate cohort may be reused for tuning. See `M-670_post_disposition_three_family_slate.md`.


## 2026-11-16 - M671 source freeze and preflight

M671 current-source audit and implementation/runtime freeze are complete. All 52 frozen file sizes/hashes verify; focused analyzer, E4+S8 path, and Rust/Python order parity checks passed; screen and conditional confirmation seed ranges validated against the shared ledger. Reserve screen 20296128-20296132 and conditional confirm 20296133-20296152; next fresh seed is 20296153. Proceed to one-shot screen, then analyzer. Confirmation remains gated on screen integrity and the frozen futility rule. The frozen treatment is the current checkout implementation, not a historical byte-for-byte M595/M596 replay. Root candidate generation/action support streak is 1; after M671 disposition, use a three-family slate. No strength result or production/champion/EX-182 change.


## 2026-11-16 - M671 invalid launch and M672 repair authorization

M671 control invocation exited argparse code 2 before gameplay because the runner supplied unsupported `--search-engine rust`; it already sets the backend through `SCRABBLE_ENGINE=rust`. No games, panel JSON, outcomes, or strength/mechanism evidence exist. Retire the full M671 screen and conditional confirmation reservation (20296128-20296152). Preserve console and run manifest. The analyzer missing-file exception follows from absent panel output, not an outcome. Invoke the Research Diversity Policy protocol-repair exception before implementation: M672 retains the exact E4+S8-vs-champion mechanism/configuration/criteria, removes only the unsupported argument in new frozen code, uses fresh seeds 20296153-20296177, and requires CLI/config/source freeze gates. No M671 seed reuse, default/champion/EX-182 change. The failed launch does not advance the substantive-family streak.


## 2026-11-16 - M672 protocol repair frozen

M672 preserves M671 playing configurations and criteria and removes only the unsupported `--search-engine rust` option. The supported backend selector is frozen `SCRABBLE_ENGINE=rust`. Fresh seeds 20296153-20296157 (screen) and conditional 20296158-20296177 are reserved. The 55-file implementation/runtime freeze SHA-256 is `e12b11cd4205712272512ea315806d52c61c3f853845405f79369b441fd319d3`. Focused tests passed (2/2); all four stage/arm command vectors parsed against the real EX-043 CLI; freeze/analyzer hashes and shared seed validation passed. Next run screen once, then integrity-first analysis. Confirmation remains gated by integrity and futility. No gameplay outcomes yet; no champion/default/EX-182 changes.


## 2026-11-16 - M672 screen integrity and continuation

M672 screen seeds 20296153-20296157 passed all frozen integrity checks: complete terminal games, exact seed/config coverage, no console/process errors, all hashes, 454.367s combined wall, and zero decision deadline overruns. Treatment-minus-champion spreads were [-112,+50,+169,+157,+25], mean +57.8 (4 positive/1 negative). The preregistered futility stop did not trigger; this is not strength/confirmation evidence. The integrity-first analyzer wrote a hash-bound authorization for the conditional 20-pair confirmation. Next: launch M672 confirm once on 20296158-20296177; no tuning/default change. See `M-672_screen_results_summary.md`.


## 2026-11-16 - M672 disposition

M672 screen and confirmation both passed frozen integrity. The screen's five deltas averaged +57.8 and passed only the futility continuation rule; screen data are not pooled. On the independent 20-pair confirmation, treatment-minus-champion mean was -1.4 with paired t95 df19 CI [-76.034,+73.234]. The adoption threshold failed; positive upper endpoint makes this inconclusive, not evidence against. Both arms were 14-0-6 W-D-L; treatment/control mean search times 712.884/155.604ms; zero deadline overruns. No strength superiority, formal EX-182 result, promotion, or default change. Retire M672 seeds 20296153-20296177; next fresh seed 20296178. Root candidate-support streak is 1; next route is a fresh three-family slate.


## 2026-11-16 - M673 slate, preregistration, and Tier-1

After M672's inconclusive champion-relative result, the new three-family slate compared (1) robust reply-policy ambiguity, (2) shared-history information-set search, and (3) phase-conditioned terminal outcome value. Select M673: minimize worst-case regret over frozen `max_score`, `max_equity`, and `level5_mix` response models, with common hidden-rack worlds and equal 1,152 selection calls/root; score held-out decisions on an independent 256-world reference. This is materially distinct from M649's one softmax and M667's Bayesian gamma mixture. Shen & How (arXiv:1909.08735) motivates only diverse opponent models/robustness measurement; no code copied, and no Scrabble transfer claim assumed. M673 preregistered before implementation. Pure selector Tier-1 tests passed 3/3; no positions or seeds used. Next inspect native engine APIs and feasibility; no data collection until freeze. Opponent action/reply policy family streak=1.


## 2026-11-16 - M673 disposition and M674 selection

M673 passed cohort integrity and exact equal-call accounting. Development mean treatment-minus-baseline worst-case regret was -0.176 (95% stratified game-cluster CI [-0.761,+0.240]); heldout mean was +0.554 (95% CI [-0.825,+2.497]) with 5/15 action disagreements. The registered improvement and evidence-against conditions both failed; classify as inconclusive and make no strength, champion, default, or EX-182 claim. Retire source seeds 20296178-20296207; next fresh seed 20296208. Do not tune on or reuse heldout utilities. The post-M673 three-family slate selects M674 in Compute allocation: regret-bound racing over action-model pairs at equal calls. It must differ materially from M648's rejected width-conditional sequential halving. Formalize and preregister before implementation or fresh data.

## 2026-11-16 - M674 disposition and M675 selection

M674 passed integrity and exact equal-call gates, but heldout treatment-minus-control worst-case regret was +0.529603 points (95% stratified source-game bootstrap CI [+0.056530,+1.137214]); 5/15 selections differed and each profile mean was positive. This meets the registered EVIDENCE_AGAINST gate for the tested two-stage racing rule. It does not falsify adaptive compute allocation generally. Do not retune or reuse M674 data. Retire seeds 20296208-20296237; next fresh seed 20296238. No strength, production/default/champion/EX-182 change. Family sequence Opponent action/reply -> Compute allocation -> Search structure, each streak 1. The post-M674 three-family slate selects M675: construct a tiny legal nonempty-bag fixture and test whether exact observation-consistent action constraints expose a strategy-fusion gap. Prior M618 found no fusion on its tested bag-empty path; M670 larger oracle overlap was infeasible. First formalize and check bounded independent-oracle feasibility, then preregister.

## 2026-11-16 - M675 exact information-set disposition and M676 routing

M675 compared clairvoyant root choices with an exact observation-consistent root best response against fixed GreedyAgent on legal reachable NWL23 states, bag 1-3, with two root decisions and exact chance. The frozen public cohort had 60 sanitized roots (29 development/31 heldout); five per split were selected prospectively by public hidden-world support ? legal-play count. All ten primary trees completed under 250k expansions/60s/2GiB. An independent physical-subset exhaustive oracle matched both policy values on every development root. Development gaps were +0.25,+11.625,+14.25,+3.25,+6.333; heldout gaps +7.25,0,+4.125,+2,+16.125 (mean +5.90; four positive). This supports a strategy-fusion value gap in this narrow finite-horizon setup only. It does not measure prevalence, engine strength, or production regret. Retire local seeds 6750001-6750003 (initial instrumentation failure, with 6750001 partially touched), 6750011-6750013, and 6750201-6750240; no Macondo seeds spent; next fresh Macondo seed remains 20296238. No default/champion/EX-182 change. Search family streak=1; post-result three-family slate selects M676 Belief state: exact support contraction after observed opponent actions, prediction calibration first. See M675 disposition/slate/checkpoint.

## 2026-11-16 - M676 three-family slate selected

After M675's bounded exact diagnostic supported a clairvoyance gap on four of five selected heldout roots, the required slate compared (1) exact low-bag rack/bag support contraction conditioned on observed opponent actions (Belief state), (2) score/phase-conditioned terminal win utility (Evaluation), and (3) calibrated reply-model ensemble (Opponent action/reply policy). Select exact support contraction. M638's frozen T6 model passed early high-phase rack prediction, M640/M641 replicated action-prediction gain, while M615's mixture missed, M642's rack-posterior predictive CI was inconclusive, and M650's particle update was runtime-infeasible. M676 is structurally different: for bag<=3 enumerate the full physical rack/bag support (<=120 worlds at rack size 7) and exact action-conditioned weights, avoiding particles. Primary transfer source: Silver & Veness POMCP (NeurIPS 2010), whose unweighted particle belief update motivates the contrast but does not establish Scrabble transfer: https://papers.neurips.cc/paper_files/paper/2010/file/edfbe1afcf9246bb0d40eb4d8027d90f-Paper.pdf. Before preregistration/data, audit M634/M635 low-bag coverage and helper failure, then verify fresh low-bag label availability, exact likelihood runtime, and frozen calibration criteria. Do not reuse M675 roots/utilities or historic M638/M640/M641 labels. No strength or production claim from a prediction result.


## 2026-11-16 - M678 component and M679 selection

M678 rack-support compatibility bitsets passed exact Counter-oracle fixtures; 100k synthetic query benchmark was 0.196s vs 19.726s naive (100.4x) across 27 rack variants. This does not establish movegen speed. Three-family slate selected M679 to integrate shared rack masks into GADDAG path traversal; move identity/count/probability parity is mandatory. No Macondo labels/seeds, strength claim, or production change. See experiments/M-678_disposition.md and M-678_post_disposition_three_family_slate.md.


## 2026-11-16 - M678 component and M679 selection

M678 rack-support compatibility bitsets passed exact Counter-oracle fixtures; 100k synthetic query benchmark was 0.196s vs 19.726s naive (100.4x) across 27 rack variants. This does not establish movegen speed. Three-family slate selected M679 to integrate shared rack masks into GADDAG path traversal; move identity/count/probability parity is mandatory. No Macondo labels/seeds, strength claim, or production change. See experiments/M-678_disposition.md and M-678_post_disposition_three_family_slate.md.

## 2026-11-16 - M679/M680 dispositions and M681 selection

M679 shared-super-rack exact likelihood passed two deterministic fixture parity checks and the fresh local runtime gate (27/27 faster, paired median ratio 0.3473, max 183.25ms). No rack prediction or strength evidence.

M680's first implementation inherited an incorrect residual-only prior. Amendment 01 corrected old-rack weights to the full pre-play hypergeometric mass, and the independent physical-subset/refill oracle passed. Corrected local exact update met frozen runtime feasibility (35 valid states, 34/35 <=1.2s, max 1.554s). The one-shot fresh Macondo cohort failed after 927.87s with the pinned helper panic; entire seeds 20296238-20296417 are retired. Partial labeled stream is sealed/unopened; no predictions or scoring. No retries or strength inference. Next fresh seed 20296418.

Family route: M680 is the second consecutive substantive Belief experiment. Three-family slate selected M681 Search structure: test public-information constrained exact root search versus a practical top-equity baseline on fresh local reachable low-bag roots, with disjoint exact oracle. M681 preregistration is filed. No M680 partial data or M675 heldout outputs are reused.

## 2026-11-16 ? M681 feasibility disposition and M682 selection

M681 Tier 1 physical-index oracle parity passed on a focused fixture (9/9 focused tests). The one-shot local cohort contained 37 eligible roots (18 development, 19 heldout), and the top ten roots per split were frozen before policy-value evaluation. Every selected development treatment run hit the registered 60-second cap. No exact treatment or baseline value was obtained; no cohort oracle comparison ran. Heldout policy values remain unopened. This is a compute-feasibility failure, not evidence for or against the strategy. Retire local seeds 6810201-6810240; no Macondo data or labels were used. Preserve all hashes and artifacts in M681 disposition.

The post-M681 slate compared Compute allocation, Opponent action/reply policy, and Evaluation/utility. Select M682 Compute allocation: a BAI-style confidence-bound best-arm allocator over a frozen root move set, compared with equal per-action sampling and scored by exact one-response regret. Kaufmann & Koolen's BAI-MCTS aggregates deeper stochastic outcomes into root confidence intervals; its guarantees require assumptions that must be checked for the Scrabble scenario sampler. This is distinct from M674's uncertainty-directed racing proxy. Do not reuse M674/M681/M675/M680 outcome data or implementations. M682 is not preregistered yet; first derive a safe reward bound, test interval coverage and public-action semantics, then freeze a fresh cohort and equal-budget protocol.


## D-M682: dispose at development feasibility gate; select public-observation search

M682 Tier 1 passed, but only two of the 12 selected development roots completed exact values and all 20 paired repetitions. Three of five attempted roots hit the exact-oracle 60-second cap, leaving at most 9/12 possible against the registered 10/12 minimum. No regret statistic was computed; heldout remains unopened. Retire local seeds 6820201-6820240. Classify as feasibility failure and leave allocator quality unadjudicated. The Compute-allocation family streak is 1. After a three-family slate, select M683 Search structure: public-observation MCTS sharing action statistics across hidden worlds, starting with tiny-world parity and externally enforced worker deadlines. No production/default/champion/EX-182 change. See M682 disposition, slate, and continuation checkpoint.


M705 disposition (2026-11-17): All 40 terminal games/profile and 125 label-blind states passed replay, tile/rack, seat, profile, and phase-support checks. Frozen profile-map minus shared-map rack Brier was -0.0000127864 (stratified game-cluster 95% CI [-0.0000533556,+0.0000267773]): advancement upper-bound gate missed; because upper >0, overall result is inconclusive, not evidence against. HASTY +0.00003611; SIMMING -0.00006168 with profile CI excluding zero. Equal-profile treatment was +0.00012509 worse than uniform, failing the guard. Within-cap fractions .925/.841. Action-likelihood prediction improvement did not transfer uniformly to rack posterior quality. No tuning or strength inference. Retire 20296538-20296617; next fresh Macondo seed 20296618. Belief family streak=1. The three-family slate selects M706 Opponent action/reply: test frozen M704 profile maps as depth-2 sampled reply policies under matched clocks on fresh games; M705 labels remain closed to tuning. See M705 disposition and slate.


M706 disposition (2026-11-17): The profile-conditioned depth-2 reply policy did not reach Macondo collection. Its local diagnostic recorded 33/80 full SearchAgent calls over 1,200ms (41.25%), including 7/20 max-score controls; the absolute wall gate fails across arms. Tier2 was also run before the probability-oracle portion of Tier1 was complete, so classify runtime as exploratory, not a registered confirmation. Post-run focused tests passed 13/13 Python and 1/1 Rust, but this does not repair stage order. Strategic hypothesis untested; no strength inference. Retire local seeds 7060201-7060220. Proposed external seeds 20296618-20296677 were not reserved or invoked; next remains 20296618. Opponent-family streak=1. Three-family slate selects M707 Belief: fixed equal-game score-weighted mixture over M704 development temperature maps for fresh rack-composition prediction. M705 labels/outcomes cannot be used for fitting or tuning. No production/default/champion/EX-182 change. See M706 disposition and slate.


M707 disposition (2026-11-17): corrected Tier1 passed; one-shot Tier2 retry failed with within-500ms rates 0.40 HASTY / 0.20 SIMMING and fallback rates 0.60 / 0.80. All fixtures were high-bag. Retire local frames 7070201-7070220 and 7070301-7070320. No Macondo seeds or labels; next fresh seed 20296618. Predictive hypothesis remains unadjudicated. Select M708 from the post-disposition slate: adaptive descending-weight mixture with certified posterior-TV bound.


M708 disposition (2026-11-17): the conservative TV bound covered exact posterior TV for all 20 final local transitions (max actual 0.000981; max bound 0.072935). Runtime gates failed: high-bag 0/10 within 500ms at 1.6-19.7s; low-bag 10/10 within cap, but SIMMING/low stopped by three components only 1/5. Repeated native traversals dominate the candidate. Retire local frames 7080201-20, 0301-20, 0401-20 (nine partial rows excluded), and 0501-20. No Macondo data/labels; next seed 20296618. Belief streak=2. Select M709 Search structure from the recorded three-family slate.


M709 preregistered (2026-11-17): bounded one-opponent-reply public-information root ranking on fresh bag-1-3 local states. Primary family Search structure, streak 1 after two Belief experiments. Rack-world distribution and expected-value helper pass focused tests; native legal move/reply adapter and independent oracle are outstanding. Keep local seeds 7090201-7090240 unreserved until Tier1/source freeze. No strength inference or production change.

M709 Tier1 update (2026-11-17): Added the native legal root/reply adapter and a tiny synthetic public-view check. `pytest tests/test_m709_one_reply.py -q` passes 5/5; it checks multiset rack probabilities against physical-index combinations, expected reply values, and Python/native legal move-set parity for roots and replies. This is not the full independent cohort oracle or transition/source freeze. Keep 7090201-7090240 unreserved.

| D-M713 | Do not advance covariance-sign-gated continuation; classify heldout result inconclusive and retire M713 roots/seeds | Treating zero observed difference as proof of equivalence or as an evidence-against result; retuning covariance gates on opened roots | A fresh, materially distinct hypothesis after a new three-family slate; any efficacy test must use new roots and unchanged promotion standards |

| D-M714 | Classify frozen counterfactual value-distillation result as inconclusive; retire M714 roots/seeds and do not tune or promote the model | Calling the positive point estimate evidence of harm despite a bootstrap lower endpoint of zero; integrating a model whose registered improvement gate failed; reusing M714 heldout data | Preregister M715 from the three-family slate: test the unchanged frozen M714 model on fresh current-SearchAgent roots with static-equity control and independent fixed-world reference; no strength claim or production integration |

| D-M715 | Stop frozen-model transfer after its first root failed result serialization; classify transfer as unadjudicated and retire all M715 roots/seeds | Retrying or imputing missing root metadata after the one-shot preregistered hard failure; reading transient first-root comparisons; claiming evidence for or against model transfer | New M716 preregistration tests a structurally different context-by-action value representation on fresh roots; implementation must validate complete result schema before seeds; no strength/promotion inference |

| D-M716 | Classify contextual interaction model as inconclusive; retire M716 seeds; do not tune or promote | Treating favorable point estimates as verified improvement; training on M714 heldout/M715 artifacts; integrating without a fresh competitive court | M717 tests a distinct Compute mechanism under an equal 32-call action-selection budget; no M716 roots or values reused |

| D-M717 | Classify data-poor Box Thirding as inconclusive; retire M717 seeds and preserve its negative point estimate as a stepping stone | Retuning r0, arm ordering, support size, or budget on M717 roots; claiming B3 superiority or general harm from the wide interval; promoting a fixed-depth diagnostic | M718 Search-family slate selects bounded delayed-resolution subgame search, first with exact tiny information-set fixtures and a seed-free bounded Scrabble feasibility gate; no M717 roots or values reused |

| D-M718 | Record exact toy mechanism as supported but Scrabble adapter infeasible at the fixed 6s cap; retire fixture 7180001 | Raising the cap, replacing the fixture, or claiming Scrabble strength | M719 three-family slate selects pairwise action ranking; fresh fixture/runtime gate must precede seeds |

| D-M719 | Stop at fixed fixture 7190001 eligibility failure before native values; pairwise hypothesis remains unadjudicated; no source seeds | Replacing the fixture under this registration, opening M714 heldout values, or claiming ranking benefit | M720 Root-support slate selects four equity anchors plus eight behavior-cell representatives at fixed width; preregister descriptors and fixture policy |

| D-M720 | Record behavior-cell support as inconclusive: zero regret difference on 20 roots; retire source frame | Claiming QD support improves strength or tuning descriptors on the same roots | M721 tests the unadjudicated frozen pairwise ranker on fresh SearchAgent roots; no M720 values used |

| D-M721 | Test frozen M719 pairwise model without refit on current SearchAgent root distribution | Refit or tune on target/heldout values; reuse M720 or M719 fixtures; claim match strength | Fresh SearchAgent roots with equity and frozen-ridge controls, common 128-world references; preregistered Data/opponent family |

| D-M721-close | Classify frozen pairwise transfer as inconclusive and retire M721 roots/seeds | Treat positive regret point estimate as established harm; refit on M721 values; claim transfer failure or strength | Select M722 from three-family slate: equal-call all-legal shallow screening vs top-12 equity shortlist, with separate common-world validation; no M721 data reuse |

| D-M722 | Preregister Search-structure experiment of all-legal shallow screening vs deep top-12 shortlist at equal discovery calls | Count broad discovery maxima as gains; share discovery and validation worlds; change call budget, thresholds, or seed frame after results | Fresh SearchAgent roots; equal 4,800 discovery calls; independent 128-world paired validation and root bootstrap; diagnostic only |

| D-M722 | Stop M722 after the first target root failed bundled parity before native value evaluation; retire the entire reserved frame | Repair and retry on any M722 seed; count the failure as strategic evidence; infer which parity subcondition failed without instrumentation | Fresh-frame M723 correctness-level continuation with Rust canonical order and separate legal-set/top-12 checks; preserve 4,800 calls/arm and independent 128-world validation |

| D-M723 | Continue the unchanged equal-call all-legal hypothesis on entirely fresh seeds after the M722 no-value integrity failure | Reuse M722 public roots/seeds/values; combine parity gates into one opaque assertion; modify call budgets or acceptance rules | Canonical Rust full-list order, separate Python/native set and control-prefix checks, one-root runtime and full source freeze before reserve; next family after M723 must differ |


**M730 disposition / M731 selection (2026-11-17):** Stop M730 at its preregistered seed-free fixture gate: only 2/20 local games yielded eligible roots, below the minimum 5. No native values, labels, evolution, or target cohort were produced. Retire fixture and Tier1 smoke seeds 7300001-7300021; M730 target frames 73001001-73001200 remain unreserved/unused. This is cohort feasibility, not algorithm evidence. The three-family slate selects M731 Search structure/endgame to test a bounded legal Scrabble information-set continuation with an independent oracle. Evaluation family streak=1; Search family streak=1. No champion/default/EX-182 change.


**M731 disposition / M732 selection (2026-11-17):** Stop M731 at the preregistered bag-one fixture gate: 2/20 eligible roots vs minimum 3, with no exact values. Retire 7310001-7310020; target ranges 73101001-73102200 remain unreserved/unused. This is cohort feasibility only. The post-disposition three-family slate selects M732 Opponent action/reply: fresh-seed competitive reproduction of M729 after a reproduced manifest-reader collision; preserve all M729 configs/thresholds and use no M729 outcomes/seeds. Search family streak=1; M732 Opponent family streak=1. No default/champion/EX-182 change.

**2026-11-19 ? M732 pre-data collection authorization within existing mission:** Select and reserve fresh M732 HASTY 20296878-20296907 and SIMMING 20296908-20296937 after Tier1/Tier2 and source freeze. No M729 seeds/logs/outcomes reused. Base freeze `cf38b34f?43681`; reservation `1433b94e?25f6b`. A pre-data scorer amendment preserves the 29/30 inclusion criterion and adds measurement of the already registered throughput gate. One-shot only; no promotion/default change.


**2026-11-19 - M732 disposition / next route:** Retire all M732 target seeds after the helper timeout/panic; no strength inference or result analysis. The source-level diagnosis is confirmed at Macondo v0.13.9 `Solver.Solve` and `endGameBest`. The three-family slate selects Compute allocation: test paired sequential best-arm identification against uniform paired allocation with equal evaluator calls on fresh local roots. M713 heldout roots/results are excluded. No champion/default/EX-182 change.


**2026-11-19 - M733 route:** After checking prior art, reject the apparent paired sequential BAI follow-up as duplicative of M377 and M682; reject joint rack/style posterior as duplicative of M697. Select Other: adversarial diagnostic position generation from M732 three-family slate. M733 preregisters disagreement-directed legal-root mining with independent holdout valuation. Implement Tier1 and seed-free feasibility only; freeze before local source seeds. No production/default/champion/EX-182 change.


**2026-11-19 - M733 disposition:** Mined roots' mean static-top-equity regret exceeded disjoint random controls by +1.79641 points/root (frozen 95% root-bootstrap CI [+0.78885,+3.00490]); diagnostic gate passed. Candidate 0 is not the SearchAgent action, all scored roots were bag 11-20, and mined legal branching was higher. No strength inference. Retire full source frame 7330201-7330600 and fixtures 7330001-7330002. Other-family streak=1. Three-family slate selects M734 fresh M704 reply-policy confirmation with standard Macondo helper budget, after seed-free gates; no outcomes or seeds reused.


**2026-11-19 - M734 disposition / M735 route:** Stop M734 at the registered seed-free Tier2 gate. Four HASTY panels completed; SIMMING/max-score timed out at 420s and three SIMMING treatments did not launch. Retire fixture seeds 7340001-7340002. Do not inspect completed fixture outcomes. No M734 Macondo target seeds reserved or invoked; 20296938 remains next. The M704 strength hypothesis is unadjudicated. Three-family slate selects M735 Root candidate generation: fresh, branching- and phase-matched diagnostic mining based on regret of the actual frozen champion-selected move. No production/default/champion/EX-182 change.


**2026-11-19 - M739 disposition / M740 route:** M739's frozen 40-game development cohort passed collection/replay integrity (20 games/profile, 448 legal choices, zero search-rack leaks), but the pooled conditional-logit treatment scored -0.45495 nats/choice versus training-selected fixed equity-softmax controls (descriptive game-cluster 95% CI [-0.55699,-0.35904]). HASTY was -0.76138; SIMMING -0.14852. The preregistered development gate failed, so confirmation seeds 20297040-20297079 were not reserved/used and are retired unused. Retire used seeds 20297000-20297039; no replacement. No strength inference or default/champion change. After the required three-family slate, select M740 fresh MAP-Elites counterexample discovery with a quota-bounded collector and exact observation-consistent regret scorer. M738 data/trace and all M739 labels are excluded.


**2026-11-19 - M740 disposition / M741 route:** M740 Tier1 passed five quota/archive tests. Its one-shot low-bag fixture seed 7400001 yielded no eligible public root; no exact regret/value computation ran and the preregistered rule forbids replacement. Retire 7400001. Source frame 7400201-7401400 was never reserved or invoked. This is fixture infeasibility, not an algorithm result; Root-family streak is unchanged. After a three-family slate, select M741 event-keyed common-random-world coupling under Compute allocation. First construct deterministic exact low-bag fixtures and prove marginal parity; no source or Macondo seeds are reserved. Champion/defaults and official gates remain unchanged.


**2026-11-19 - M741 primitive Tier1 slice:** Added stateless keyed BLAKE2b/rejection-sampling primitives and keyed Fisher-Yates world shuffling. Focused Tier1 command passed 10/10 in 0.16s. Scope is deliberately limited: no NWL23 fixtures, exact hidden rack/bag marginal parity, rollout value, variance, regret, or strength inference. Next implement deterministic legal fixture and independent exact physical-world enumeration; no data or seeds are used.


**2026-11-19 - M741 fixture disposition / M742 route:** M741's primitive event-key tests passed 10/10, but its frozen seedless six-rotation fixture generator produced five eligible roots where six were required. No root rows, exact values, rollouts, covariance, regret, or Macondo seeds were retained/used. The fixed rotation set is retired with no addition. This is infrastructure-only; M739 remains the last substantive experiment (Opponent action/reply, streak 1). M740's similar fixture failure is also infrastructure-only; its registered Root family does not enter the substantive streak. The three-family slate selects M742 time-bounded public-observation Search in direct Macondo play. First audit M683/M736 interfaces and current opponent/clock configuration; preregister and freeze before implementation or seed reservation.


**2026-11-19 - M742 preselection audit correction:** The initial post-M741 slate selected direct public-observation MCTS before auditing EX-242. The existing EX-242 result shows its shared-info UCB MCTS was crushed on the five-game Macondo-simming screen (-50.8 mean), so a near-identical direct MCTS test is not a new hypothesis. Supersede that selection before preregistration. The corrected three-family slate selects delayed-resolution hidden-history subgame search: a different mechanism, with M718 abstract exact support but unresolved Scrabble feasibility. No code/data/seeds exist for M742. First audit M718 interfaces, then preregister exact toy parity and bounded Scrabble runtime.

**2026-11-19 - M742 disposition / M743 route:** The sequence-form tree compiler passed synthetic Tier 1 (5 focused tests; 100 deterministic tree values matched the independent normal-form LP within 1e-8). Its frozen three-world NWL23 adapter exceeded the 20-second parent cap and produced no worker report; no diagnostic value or policy was saved. Mark `FAIL_PARENT_RESOURCE_CAP`, bottleneck unidentified, and retire the fixture/runner without an unchanged retry. No M742 Macondo seed or strength result. M742 is Search family streak 1. The three-family slate selects M743 Evaluation: preregister a fixed lead/volatility-conditioned terminal utility, paired Macondo seeds, win-rate metric, and mean-spread guard before code or data. Champion/defaults/EX-182 unchanged; next fresh seed 20297080.


**2026-11-20 - M743 collection disposition:** Macondo CGP helper exited 3221225794 during game 55; preserved stream contains 54 completed games and one incomplete game. No panel JSON or calibration analysis. Retire all M743 seeds 20297080-20297179 per one-shot rule, no replacement; next fresh 20297180. This is an infrastructure failure, not hypothesis evidence. M744 selected from a documented three-family slate; no production/champion/EX-182 change.


**2026-11-20 - M745 correctness disposition:** Focused Tier-1 run passed generated cases 0, 59, and 119; case 60 failed exact value parity (-1 vs -3). Pytest continued to case 119; the full runner was not invoked. Retire all registered seed-74501 cases; no code repair/retry on them. Search-family streak=2, so next hypothesis must use a different primary family and a fresh three-family slate. No Scrabble/Macondo data, strength or promotion result.


**2026-11-20 - M746 disposition:** All 240 synthetic cases completed with integrity. The preregistered joint smooth/mixed advancement gate failed: Smooth treatment-minus-control regret -0.0281, 95% paired case-bootstrap CI [-0.0532,-0.0037], missing the required -0.25 effect; Mixed +0.0171, CI [-0.0099,+0.0452]. Rare-catastrophe harm criterion did not trigger. No Scrabble feasibility or strength result. Compute-family streak=1. Preserve and retire the suite; next make a three-family slate.


**2026-11-20 - M747 disposition:** 240 synthetic roots completed. Stable regime delta regret 0.000 (control already included the full-reference best action); Moderate +0.002027 (95% bootstrap [0,+0.006082]); Rank-Reversal -2.636008 ([-2.812728,-2.461188]). The preregistered stable/moderate advancement gate failed; stress result is not strength evidence. Root-support streak=1. Next: make a three-family slate and investigate the real pilot/deep rank relationship before considering a follow-up.


2026-11-20 / M782: Close the uniform 8-vs-16 budget route with no selection. Eight clusters passed integrity, but paired strength and absolute-strength gates failed/inconclusive; do not confirm or promote either budget. Do not extend uniform-32 unchanged after M781 watchdog failure. Route M783 to source-level evaluation of Macondo RangeFinder and Mitsake full-rack posterior methods; preregister fresh predictive validation and inference cost before implementation/data access. Predictive success alone cannot change the champion or production defaults.

2026-11-20 / M783 route audit: The proposed full-rack RangeFinder predictive screen substantially duplicates M539-M553, which already exercised pinned RangeFinder with history-backed states, found unstable/inconsistent lift, exceeded the decision context, and failed both registered tactical-value checks. M782 was against `SIMMING_BOT` and did not use RangeFinder. Do not reserve seed 20297436 or repeat a predictive-only study. This is a route no-go, not a new inference falsification. Re-rank remaining integrations under the owner directive before selecting M784; champion/defaults unchanged.

2026-11-20 / M784 rerank: Audited prior mechanisms and source state, including EX-225 legal-state rollout (ambiguous), EX-240 complete-game rollout (ambiguous/high cost), EX-227 branch-complexity clock (crushed/saturated), and EX-277 move-stability stopping (27.28% less compute; unmatched). Repeating these unchanged is not justified. Select M785's game-level time bank: hold a frozen per-game compute allowance and transfer stability-stop savings to later uncertain roots. This is a new allocation level and directly tests the owner directive's adaptive-thinking objective. Preregister before code; require budget accounting and an instrumented transfer witness before seeds. No seed reserved; next fresh official seed remains 20297436. Champion/defaults unchanged.

2026-11-20 / M785 implementation audit: Initial clock-only code would not expand the move-stability loop beyond 64 trials; caught before any competitive data. Prereg amendments 01-02 add a cap-derived treatment horizon (64→128) and state that unused base time can come from early stability stopping or completing the fixed horizon below cap. Seedless controlled fixtures verified 768→512 completed samples under treatment (64 then 128) versus 768→256 under fixed control, with legal moves and no overrun; tiny lexicon, mechanism evidence only. Focused Python/native tests passed; Rust 96 passed / one long pre-existing test filtered. Do not reserve official seeds until representative transfer pilot, diagnostic audit, and source freeze complete. Champion/defaults unchanged.

2026-11-20 / M785 Tier 1: Native NWL23 seedless pilot verified a low-work legal exchange fallback transfers 5975.6ms to a later unresolved root. Treatment assigned 128 trials / 11975.6ms and completed 1007 samples; fixed control used 64 / 6000ms and completed 494. Legal actions and zero overrun passed. This is mechanism evidence only; treatment wall was ~2.03x control on the diagnostic. Earlier cap-only attempt and two timing defects were caught and fixed before seed reservation. Source freeze is recorded; reserve seeds 20297436-20297440 for five paired two-seat-swap clusters, one-worker Macondo, no retries. Next execute the exact zero-game preflight; if any mismatch, stop before game invocation. Champion/defaults unchanged.


2026-11-20 / M785 integrity disposition: The frozen zero-game preflight passed, but the first dispatched cluster failed before either arm started a game. Both children rejected the explicitly registered cooperative movegen flag in the SearchAgent config guard. No opponent helper calls or competitive outcomes occurred; 20297436-20297440 are retired, with no retries or aggregate. This is an implementation defect, not a falsification. Removed the contradictory guard restriction and added a regression test; focused test passes. Repeating the same preregistered screen requires a fresh block, registered as M786 at 20297441-20297445. Champion/defaults unchanged.


2026-11-20 / M786 integrity disposition: Both arms on seed 20297441 passed launch/config and helper coverage, and paired initial states matched, but each reached the frozen 900s arm watchdog with an incomplete two-game panel. Each arm recorded 29 turns and 14 helper calls; direct helper CPU was 858.594s control and 843.250s treatment, with no helper timeout. No competitive outcomes. Retire 20297441-20297445, no retry or aggregate. This identifies an underestimated one-worker operational bound, not a strategy result. M787 prospectively doubles the arm watchdog to 1800s and sets 3700s per cluster based on observed throughput; total remains capped at eight hours. Fresh block 20297446-20297450. Champion/defaults unchanged.


2026-11-20 / M787 integrity disposition: Control arm completed both games in 1623.15s, with 49 turn rows and 24 direct helper records. Its bank diagnostics were present under `search_diagnostics`, but the frozen collector looked at top level and falsely failed the arm; the runner had already started treatment. Stopped the treatment process tree after the first failed arm integrity check. No valid pair/outcome; retire 20297446-20297450, no retry or aggregate. Found analysis defect too: `games_detail.wall_seconds` includes Macondo time, so it cannot represent Mitsake decision wall. M788 freezes corrected diagnostic path, immediate stop-after-arm-failure, and resource calculation from `full_decision_wall_ms_by_decision`; fresh seeds 20297451-20297455, unchanged strength gates and 1800s/arm, 3700s/cluster, 8h total.


2026-11-20 / M788 integrity stop: Corrected checker passed the saved M787 control report after normalizing only its experiment id; per-game bank fields and assigned trajectories were present under `search_diagnostics`, and Mitsake decision wall from game rows summed to 105.462s vs 1618.131s whole-game wall. M788 then stopped seed 20297451 at the 1800s arm watchdog with 41 turns/20 direct helper records and 1664.547 helper CPU seconds; no complete panel, treatment not started. Retire 20297451-20297455, no retry/aggregate. M789 keeps all strength/resource criteria and collector fixes, raises watchdog prospectively to 2700s/arm and 5500s/cluster from observed throughput, same 8h total; fresh 20297456-20297460.


2026-11-21 / M789 closed: All five paired clusters passed integrity. Spread delta +19.9 (95% cluster-t CI [-88.96,+128.76]); treatment absolute mean -27.7; bank/fixed decision-wall ratio 1.161 [1.141,1.181], CPU ratio 1.154 [1.132,1.175]. No advancement, confirmation, or promotion; champion/defaults remain unchanged. The frozen analyzer was not modified after its pre-data `game_index`/`index` schema bug surfaced. A separately hashed recovery script added the correctly named key plus explicit seat-swap checks and emitted the preregistered aggregate. Next: audit confidence-based stopping/elimination against pinned Macondo and Mitsake, with no seed reservation until a valid utility and calibration plan exist.

2026-11-21 / M790-M791 confidence stopping closed: pinned-source/utility audit followed by two independent synthetic CS constructions. M790 paired Hoeffding mixture saved 0.87% separated-arm work; M791 predictable plug-in empirical-Bernstein saved 0.28%. Both passed the finite synthetic no-false-elimination diagnostic but failed the frozen >=15% work gate; neither certified a root. No official seeds, production changes or strength inference. Do not tune/repeat. Return to a source-backed integration with a real-position and competitive evaluation path; fresh official seed remains 20297461, unreserved. Details/checkpoint in `experiments/M-790_disposition.md`, M791 artifacts, and `session_checkpoints/2026-11-21-M791-prpl-eb-closed.md`.


2026-11-21 / M792-M793 decision: Keep adaptive depth serial and opt-in; do not enable the parallel four-ply route until same-world parity, tile transitions, forced interruption, fallback accounting, and PRNG rollback pass. M792 feasibility is not strength evidence. Fresh official seed 20297461 remains unreserved; no commit/push or promotion.


2026-11-21 / M793-M794: M793 exact-world parity, blank transition, forced interruption, RNG rollback, cap fallback and seedless parallel dispatch passed. Keep the algorithm opt-in. Proceed to preregistered M794 eight-cluster fixed-depth-vs-adaptive-depth SIMMING screen. Source freeze (23 hashes), seed reservation 20297461-20297468 and exact-command zero-game preflight passed. Next action is integrity-gated collection; no outcome peeking. No strength result, confirmation, or production change yet.


2026-11-21 / M794 disposition: eight paired clusters passed integrity. Adaptive four-ply treatment did not pass its registered development gates (paired +6.0, t95 [-26.32,+38.32]; absolute +16.75, t95 [-8.23,+41.73]); no candidate selected or confirmation authorized. Decision wall vs Macondo was low for both arms (0.04198 control / 0.05099 adaptive), while Mitsake CPU was only 1.69% / 2.29% of Macondo CPU. Four-ply route activated 13/180 turns, zero cap/fallback. M794 seeds consumed; next fresh 20297469. Select a new six-ply late continuation hypothesis for preregistration and correctness/feasibility gates; no seeds reserved.


2026-11-21 / M795 preregistered: six-ply parallel continuation in the same 9-14-unseen band, fixed depth-two control, M794 competitive gates retained. It extends the source-cited Macondo phase horizon beyond the verified four-ply approximation, but is unverified. Next implement behind opt-in and require same-world serial parity, per-ply conservation including blanks/terminal/bag exhaustion, forced interrupt/PRNG rollback, legal cap fallback and seedless NWL23 dispatch feasibility. Proposed fresh seeds 20297469-76 are not reserved.


2026-11-21 / M796 disposition: stop at the registered first integrity failure; retire all seeds 20297477-20297484; do not analyze outcomes or aggregate. Windows Modern Standby after explicit Power Button events suspended the collector despite the accepted/released execution-state request. No six-ply strength inference; preserve the hypothesis for a suitable host, keep champion/defaults unchanged, and do not retry on this machine until execution environment availability is resolved. See experiments/M-796_disposition.md and session_checkpoints/2026-11-21-M796-power-button-stop.md.

2026-11-22 / M799-M800: Preserve the preregistered one-bag shared-PEG-TT experiment as non-promoting. M797/M798 generator failures had no search evidence. M799 established 8/8 state-generation feasibility but its first control call failed after native-search entry due to the global Python extension lacking a diagnostic accessor; exclude the possibly evaluated state 7990001. M800 used the project venv for seven remaining states; 14/14 calls completed, actions matched, but every arm hit the fixed 6s cap and no paired case completed all 32 finalist/world evaluations. Treatment cross-world hits in 3/7 positions are insufficient to meet the frozen gate. Do not tune caps, reuse cohorts, or infer strength. Keep champion/defaults unchanged. Next audit PEG1 world expansion and TT key/work semantics; any new computation structure requires fresh preregistration.

2026-11-22 / M801: Retain exact duplicate-face weighted aggregation as an opt-in, mathematically parity-verified stepping stone, but reject its current fixed-budget package. The fresh eight-position pilot had duplicate faces in 7/8, yet both arms capped everywhere; treatment added no physical-equivalent completed world mass, with median mass ratio 1.00 and mass-per-node ratio 0.962. Do not tune/reuse these seeds or promote. Evidence points to timeout salvage and world-major scheduling as the stronger bottleneck. Next preregister common-depth round-robin across all finalist/world pairs; require identical evaluation horizon across candidate moves and exact parity/interruption tests. Champion/defaults unchanged.

2026-11-22 / M802-M803: Retain common-horizon round-robin and exact multiplicity aggregation as correctness-verified stepping stones, but reject the tested fixed-budget packages. M802 reached full depth one in 5/8 fresh states vs a 6/8 gate. M803 grouped treatment reached 4/8, equal to physical round-robin control, with zero 25% mass lifts. Do not rerun/tune seeds 8020001-8030008 or promote either flag. Close these PEG efficiency variants for the 6s/four-finalist configuration and rerank a different structural integration family. No strength claim; champion/defaults unchanged.

2026-11-22 / M808-M809: Keep the bagless common-horizon route opt-in; local integration and action-space correctness passed, but neither experiment measured strength. M809 added pass to the restricted root and preserved it during broad-screen pruning, with focused Rust parity/interruption, release build, and Python bridge tests passing. Do not promote or change defaults. Exchange is illegal with an empty bag; the rules require at least seven bag tiles. After the competitive host is resolved, preregister a fresh equal-compute screen against pinned M794 using unreserved official seed 20297485; apply the existing advancement gate unchanged.

2026-11-22 / M810: The bagless horizon candidate had no path through the authoritative EX-043 panel. Add and retain a default-off `--search-bagless-horizon-endgame` option, thread it into SearchAgent through existing config guards, and emit the selected flag in result JSON. Focused panel/match/agent tests passed; fake panel only, no match or seed. Colab T4 smoke and cleanup succeeded, but do not transfer project or NWL23 assets until a Linux panel/runtime preflight and applicable NWL23 cloud-processing rights are established. Champion/defaults unchanged.

## 2026-11-22 - M811 cloud dependency boundary

M811 established that the M808/M809 native package builds/imports on Colab T4 (Python 3.13.16, Rust 1.99.0) and that EX-043 exposes the route. The helper source depends on two context-bound Macondo diagnostic APIs absent upstream v0.13.9. Automatic Go module resolution also transferred the Macondo module data tree into the ephemeral runtime, contrary to M811's frozen scope; cleanup was confirmed. No Mitsake NWL23 asset or game data was used. Stop implicit Macondo fetches. Any follow-up cloud build must package an audited source-only Macondo dependency with an explicit hash allowlist and no data/model/lexicon/binary/test assets, or await rights clarification. This is infrastructure evidence only; no strength inference or seed use.

## 2026-11-22 - M812 source-only helper build

A hash-verified source-only Macondo package (211 non-test Go files, exact local v0.13.9 context-bound source, GPL license; no data/model/lexicon/binary/test fixtures) resolved locally and built the CGP helper on requested T4 under Go 1.27.2. First attempt's replacement path was one directory too shallow; after correcting only that runner path, the identical archive passed and Colab cleanup was confirmed. Do not resume matches yet: NWL23 cloud-use rights and runtime helper CPU/lifecycle telemetry remain open. No strength inference or seed use; champion/defaults unchanged.

## 2026-11-22 - M813 portable process telemetry

Added a POSIX helper runner using per-PID wait4 resource usage, procfs CPU-limit sampling, temporary-file output capture, and common trace fields; Windows GetProcessTimes behavior remains in place. Synthetic Linux/WSL2 and Windows checks passed, including exact child CPU comparison, sibling isolation, CPU watchdogs, timeout/reaping, output hashes, and nonzero status. This enables future Linux compute accounting but is not a Macondo game or strength result. Next resolve NWL23 cloud-use rights; no seed or defaults changed.

## 2026-11-22 - M814 asset-free helper launch

Keep using only the explicit source-only Macondo replacement for cloud helper checks. M814 showed it can build and reach the required-CGP guard through POSIX telemetry without Macondo module/data retrieval. This closes the narrow no-input launch integration, not full panel runtime or rights. Ordinary Go dependencies were downloaded. Do not transfer NWL23/derived assets, reserve or invoke 20297485, or infer strength until project cloud-use rights are established and the panel preflight is complete. Champion/defaults unchanged.

## 2026-11-22 - M815 NWL23 cloud-rights audit

Repository provenance/benchmark records do not contain a license grant or cloud-use terms. NASPA public NWL2023/FAQ pages describe a developer access route and direct free-software developers to contact NASPA for details, but do not resolve this project's ephemeral third-party cloud scope. No external message sent. Keep NWL23 and derived assets local and 20297485 unreserved until the existing grant or owner clarification resolves scope. See experiments/M-815_nwl23_cloud_rights_audit.md.

## 2026-11-22 - M816 bagless endgame diagnostic

M816 observed better Macondo action alignment for M808/M809 bagless horizon treatment (6/8 vs default 4/8) on eight fresh local positions, but the treatment cost about 24.7x default decision wall. Macondo used up to 16 threads, making the wall comparison resource-mismatched; this is not strength or exact-optimality evidence. The next useful engineering question is whether shared-horizon root continuations can use multiple workers without changing common-depth actions or increasing CPU unacceptably. Keep the route opt-in. See M816 disposition and artifacts.

2026-11-22 / M822 decision: close the conservation-aware leaf agreement experiment as a directional no-go. Preserve its default-off implementation as a reference. Do not spend more strength-evaluation budget on this exact implementation. Since the full move-generation fraction cost is high and the cohort root racks all had zero stuck score, test Macondo?s exact cross-set zero shortcut plus full-generation fallback (M823) before any new strength claim.

2026-11-22 / M825 decision: preserve shared-mask reuse as a default-off efficiency optimization; it passed CPU and same-depth parity gates but conveys no strength claim. Validate the post-freeze deadline-guard correction before wider use. Stop repeating ordinary bagless conservation samples: M822/M824/M825 root states had zero opponent stuck score. M826 targets fresh positive-stuck positions.


2026-11-22 / M826 decision: close the positive-stuck diagnostic at its frozen 8-state capture requirement. Five qualifying states among 103 eligible and 100 seeds were insufficient; no outcome comparison occurred. Do not extend/reuse this cohort or draw an algorithm conclusion. Next audit calibrated spread-utility anytime search against EX-214 and pinned Macondo Stop99, then preregister only if the mechanism and failure boundary differ materially.


2026-11-22 / M827-M828 decision: retain M827 only as a synthetic mechanism result. M828 failed the frozen real-position transfer gate (contrast MSE +8.42%, improvement on 1/6 roots). Close this estimator/features/budget combination without tuning or cohort reuse; leave production defaults and champion unchanged. Select a fresh equal-width Pareto support mechanism diagnostic as M829, motivated by the independent M819 support omissions and M821 width-24 signal. Do not reuse M744 fixture/source cohorts.


2026-11-22 / M829-M830: M829 is an infrastructure stop (12-action truncation mismatch; zero rollout evaluations). M830 corrected support accounting and completed fresh roots; treatment changed no selected action in 6/6 and added 3.40x median ranking cost, so close this exact Pareto support rule without cohort reuse. Next select fixed blank-count-stratified common-rack sampling as a new mechanism; test synthetic nonlinear response first. External transfer notes and alternative-family slate: `experiments/M-831_research_slate.md`.


2026-11-22 / M831: close the fixed blank-count proportional sampler at its registered synthetic gate (13.33% contrast-MSE reduction vs 15% required). Preserve the modest aligned regret signal and null robustness as stepping stones; do not rerun seed 83101 or test real roots. Select M832 adaptive, contrast-aware stratum allocation as a different mechanism, motivated by the gap between fixed proportional and oracle Neyman allocation. Preregister a bounded heteroscedastic synthetic test before implementation/evaluation; see `experiments/M-832_research_slate.md`.


2026-11-22 / M832: All preregistered adaptive blank-stratum allocation synthetic gates passed. Aligned contrast-MSE reduction 31.01%, paired regret-gain 95% CI [+0.01359,+0.01915], null penalty +0.00243, common-mode allocation TV 0.08327, maximum absolute bias 0.00329. This supports the allocator only under tested synthetic distributions. Preregister the separately authorized fresh-root transfer test with held-out worlds before running it; no engine integration, strength inference, champion/default change, NWL23 cloud processing, or official seed use.


2026-11-22 / M833-M834: Close the exact M832 bonus-4 blank-stratum allocator for the M736 depth-two kernel. M833's late-draw transfer reduced held-out contrast MSE only 0.239% with 1/6 roots improved and sparse active strata. M834's eight-root opening transfer, with all three strata active, worsened aggregate contrast MSE 0.668% and improved only 3/8 roots; root-cluster bootstrap interval [-0.254,+0.248] includes zero. Reference regret was not materially worse. M834 had two archived resource stops and one complete fresh-frame run; its registered secondary dispersion summary was omitted and documented. Do not tune or reuse roots/worlds. No Macondo strength test, integration, or default change. Next select from a distinct-family slate.

| D-M835 | M835 exchange posterior remains research-only after exact parity; next gate is synthetic policy-mismatch robustness before any fresh real-opponent cohort | Exact implementation parity is not evidence that an opponent chooses uniformly among legal exchanges | Current agent models, champion, and production defaults |

| D-M836 | Quarantine M836's deterministic synthetic values because its corrected pre-run freeze did not exist | The chained command continued after the freeze path error; no outcome may count toward preregistered gates | M835 exact transition primitive remains research-only; no synthetic robustness conclusion |
| D-M837 | Close the 16-world lower-tail support overlay at the tested width and low-branch regime | Six fresh roots changed support but changed no selected actions or held-out value/regret | Do not tune/reuse M837 data; require another mechanism family for the next cycle |

| D-M838 | Advance the independently implemented ISMCTS prototype only to a fresh local Scrabble feasibility diagnostic | Synthetic strategy-fusion witness and control gates passed; no real-game evidence | Production integration, strength panel, champion/default change, and any implication of equilibrium convergence |

| D-M839 | Proceed with a narrow post-transition information-set feasibility test, not a new MCTS strength screen | M683 root-key and four-rollout checks did not verify second-own-decision merging after real Scrabble draws; M688's broad two-decision runtime test failed and M742's exact tree hit a resource cap | Freeze M839, run only the ten-seed local NWL23 frame; no Macondo, production, or strength claim |

| D-M839 | Close M839 as a protocol/resource failure and retire the entire source frame | Its cooperative clock could not interrupt synchronous legal-action generation; no outcome artifact exists | No unchanged retry; next substantive experiment uses Belief family after two consecutive Search experiments; preserve champion/defaults and competitive seed ledger |

| D-M840 | Select persistent latent-type exchange belief from the required non-Search slate | M835's uniform one-action posterior is exact but policy-specific; M836's one-observation output is quarantined; sequential latent-parameter Bayesian modeling offers a distinct mechanism with an exact finite oracle | Freeze new policy pair/pools and test against reset-type model on independent synthetic episodes only; no M839 seed or M836 output reuse |

| D-M840 | Keep exact latent-type filter as a verified research primitive, reject its registered predictive-utility claim for this model pair | Oracle parity passed, but Brier reduction was 0.0435% vs 5% gate; pool 2 policy preferred-actions never differed | Do not tune policies/pools or reuse M840/M836 evidence. Select a new three-family slate; M839 cap failure makes hard process-level timeouts and durable progress the immediate infrastructure candidate |

| D-M841 | Validate a parent-owned timeout before any new local game fixture generation | M839 showed a child-side cooperative clock cannot interrupt synchronous legal generation; no M839 algorithm values exist | Use only synthetic children; passing enables a new preregistered frame but does not restore 8391001-8391010 or claim Scrabble strength |

| D-M841 | Use the verified direct-child watchdog for a fresh local feasibility diagnostic | Synthetic fast/blocked controls passed all eight gates with durable logs and reap in 1.010s | No process-tree claims; M839 seeds remain retired; no strength or production inference |
| D-M842 | Close the fresh information-set frame as a resource stop | Fixture found at 8421001/ply 34; audit exceeded 120s and no values or state were durable | Retire 8421001-8421010; do not replay or increase timeout; no algorithm inference |
| D-M843 | Preserve the exact VOI primitive but quarantine the pre-freeze output | The deterministic synthetic run matched its exact oracle, but source freeze came after execution | Do not cite as confirmation or rerun same cases; next experiment requires fresh preregistered data and pre-run freeze |

| D-M844 | Close the frozen play-choice posterior run as a resource stop; do not repeat unchanged | Source freeze/preflight and focused tests passed, but child produced no output in 30s; stage cannot be localized | No Brier or strategy inference. Next use a three-family paradigm-shift slate and require durable stage checkpoints |

| D-M844-C01 | Reclassify selected M844 candidate as redundant after audit | Existing EX-222/M528/EX-230 evidence already tests observed-play rack posteriors and counterfactual action likelihoods | Preserve immutable M844 artifacts; no retry/tuning or evidence claim. Selection audit must search registry and implementation before slate selection |
| D-M845 | Select main-diagonal canonical transposition as Tier-1 feasibility candidate | M807 demonstrates a runnable exact bagless search target; StateKey has no canonicalization. QD ranker work (M669/M730) and information-set-search feasibility (M838/M839/M842) have direct precedent or resource problems | Preregister strict automorphism and exact-parity falsifiers before implementation. No full symmetry group, Macondo, official seed, production integration, or strength claim |

| D-M846 | Treat synthetic transpose-key node reduction as a Tier-1 signal only | Values and mapped legal actions matched; symmetric fixture nodes fell 32.09%, asymmetric fixture unchanged. CPU and reachable-state transfer untested; detailed prereg was post-implementation, so exploratory only | Keep test-only prototype; next test fresh reachable bagless states under M847's CPU/node gates. No production or strength claim |
| D-M847 | Preregister fresh reachable-state transfer before implementing a diagnostic API | M846 shows a 32% node reduction only on deliberately symmetric synthetic boards and no node reduction on an asymmetric board | Test reachability, exact parity and compute overhead under equal roots; retire the whole local seed block on resource/protocol failure. No Macondo/official seeds/default changes |
| D-M847 | Close transpose-key transfer after the registered node gate failed | Eight fresh reachable bagless states had exact parity, but all were asymmetric and treatment node counts equaled control; CPU timer quantization invalidated the speed metric | Do not pursue strength testing or rerun this cohort. Preserve the opt-in implementation as an unpromoted diagnostic; next select via a three-family slate. |
| D-M848 | Select exact late-game utility disagreement diagnostic from a three-family slate | M847 failed to transfer symmetric TT savings; M780 empirical W/D/L comparison missed advancement and cost more, while exact bagless outcomes can isolate objective disagreement without rollout noise | Preregister a bounded evaluation-family fixture and fresh reachable diagnostic; no strength/default claim. |
| D-M849 | Quarantine exact objective test after provenance and resource failures | The selected test reused an M846 synthetic fixture and full recursive oracle exceeded 60s after environment repairs; no values returned | No Tier 2; do not repeat fixture/solver. Next slate selected sampled Scrabble information-set search. |
| D-M850 | Select shared-information-state search for M851 | M838 supports toy strategy-fusion mechanism; M839/M842 exact-world enumeration timed out; ISMCTS offers sampled world search with decisions merged by observable state | Implement only after preregistering fresh Scrabble-specific identity/legality fixtures; no strength/default claim. |
| D-M855 | Close one-reply Scrabble ISMCTS merge feasibility as a narrow no-go | All 128 legal determinized rollouts reached a future own decision, but no observable key repeated across different hidden opponent racks; gate 0/8 vs >=4/8 | Do not deepen or retune on this cohort. Search streak reached two; next slate must compare other families. No strength inference. |

| D-M856 | Select fixed-tail CVaR finite-outcome mechanism test for M857 Tier 1 | M780's win/loss objective did not establish strength and M849 yielded no values; exact finite distributions can isolate lower-tail effects cheaply. Belief and root-QD alternatives have close prior work and unresolved predictive/selection bias. | Freeze one tail fraction and independent finite-distribution oracle. Require lead/trail counterexamples and common-shift null; no data/seed/production change. |

| D-M857 | Keep score-conditioned CVaR as an isolated research primitive after Tier-1 pass | Exact finite tests validated the implementation and intended constructed rank reversals; no actual position or rollout distribution was evaluated | Do not integrate or tune. A fresh local equal-scenario transfer study is required before any decision-value claim; report mean-spread and W/D/L separately. |

| D-M857-C01 | Reclassify M857 as redundant mechanism validation | Native margin_cvar25 already implements state-conditioned lower/upper CVaR; M630/M631 tested the route, and their prior-work audit recorded the overlap | Preserve the isolated 20-test arithmetic result, but do not treat as discovery/transfer authorization or modify production CVaR. New slate must audit symbols and experiment history. |

## 2026-11-22 — M858 selection

After the Search-family streak, compared Compute, Belief, and Evaluation candidates with source/history audit. Selected M859 exact two-step contingent computation planning as a seed-free Tier 1 mechanism test. Its result cannot establish Scrabble transfer or playing strength. Do not touch champion/defaults; freeze source hashes before execution. Details: `experiments/M-858_three-family_slate.md` and `experiments/M-859_dynamic_voc_preregistration.md`.

## 2026-11-22 — M859 Tier 1 disposition

Exact finite two-query adaptivity passed the frozen oracle and controls after a test-fixture-only amendment. Preserve the v01 failure record and v02 pass; no Scrabble transfer or strength inference. Champion/defaults unchanged. Proceed to a fresh three-family slate. See `experiments/M-859_results.md`.


## 2026-11-22 — M860 selection and preregistration

Selected OOS after comparing Search, Belief, and Evaluation alternatives. Preregistered a seed-free exact finite nonlocality test; a pass only validates this mechanism and cannot authorize Scrabble integration or strength claims. See experiments/M-860_three-family_slate.md and experiments/M-860_oos_nonlocality_preregistration.md.

## 2026-11-22 ? M860 disposition and routing

Do not promote OOS or treat M860 as a verified mechanism pass. The absolute 16k toy convergence gates passed, and the 4k paired direction was positive, but its +0.01621 mean reduction missed the frozen +0.05 practical threshold. Post-run review also found that the frozen test did not independently enumerate the terminal proposal mixture and had no distinct full-tree CFR reference. Keep the outputs as exploratory evidence, do not replay the streams or lower the gate, keep champion/defaults unchanged, and rotate the next slate away from Search. See `experiments/M-860_disposition.md`.

## 2026-11-22 ? M861 selection

Selected POMCP-style belief/history-tree planning after comparing Belief, Compute, and Evaluation candidates. The test adds stochastic observation updates absent from M838 and tests sequential planning rather than posterior calibration from M840. Exact oracle and three observation controls are preregistered before implementation. No Scrabble or strength claim. See `experiments/M-861_three-family_slate.md` and `M-861_pomcp_observation_tree_preregistration.md`.

## 2026-11-22 ? M861 v01 stop and v02 repair

The frozen test failure was an exact-rational versus binary-float representation assertion. It was caught before the runner, so no M861 outcome was generated. Preserve v01 artifacts. Amendment 01 uses an explicit tolerance and retires the smoke-touched seed from the runner, reserving fresh labels 8611001-8611016 without changing any gate. Execute only the v02 source freeze, once.

## 2026-11-22 ? M861 result and next direction

M861 passes its finite POMCP/history-tree action gates, but does not validate value calibration: the noisy SAMPLE arm averaged .65136 versus its exact .70 value and was sampled only 768-4,770 times of 20,000. Keep the implementation isolated and do not infer Scrabble strength. Use this anomaly to compare root compute allocation, posterior-particle stratification, and cross-fitted evaluation in M862. Preserve M860 as exploratory only and leave champion/defaults unchanged.

## 2026-11-22 ? M862 slate refinement from current primary research

After the initial root-allocation slate, a source-level search found Li, Nguyen & Jun (arXiv:2605.11324v1, 2026), an epsilon-agnostic fixed-budget Successive-Rejects algorithm for max-min trees. Its gap-based leaf and whole-subtree elimination is a structural fit for root/reply search, but its theory assumes independent sub-Gaussian leaf rewards. Refine the selected hypothesis to test common-world paired returns within SR-MCTS under aligned, null, and heterogeneous correlation controls. Do not claim the paper guarantee applies to the paired adaptation. See `experiments/M-862_three-family_slate.md`.

## 2026-11-22 ? M862 preregistration and freeze

The paired-world SR-MCTS adaptation is frozen for a synthetic correlated max-min tree. The treatment couples world shocks across leaf sample indices; the independent SR-MCTS is the primary comparator, with paired/unpaired uniform controls. Discovery and held-out confirmation seeds are separate. The published independent-leaf guarantee is explicitly not claimed for the treatment. Run once under the frozen cap; see preregistration and source_freeze_v01.

## 2026-11-22 ? M862 source freeze v02

Before any fixture execution, added the missing independent rational leaf-support audit under amendment01 and captured source freeze v02. Freeze v01 was not run. Algorithm, seeds, work cap, and gates remain unchanged. Execute only v02 once under the registered limit.

## 2026-11-22 ? M862 v02 stop and v03 repair

The deterministic reference fixture caught a reporting error after SR-MCTS eliminated a complete subtree. The search recommendation/elimination was not implicated, but v02 failed correctness and the runner did not start. Preserve the failure. Amendment02 fixes only diagnostic aggregation, retires the unused seed block, and freezes fresh labels for v03. No outcome data or gate changes.

## 2026-11-22 ? M862 pre-run stop

The final frozen focused test failed exact equality between an accumulated float diagnostic and 0.2. The independent action, leaf-count, and elimination reference had matched. The runner never started; no registered stream was consumed. Do not repair or replay M862. Treat the algorithm hypothesis as untested and rotate to M863 Evaluation, using a fresh exact tree to test held-out root-value evaluation. See `experiments/M-862_disposition.md`.


## 2026-11-22 — M863 pre-run stop

The final M863 source freeze passed its hash audit, but focused tests returned 2/3 because the work-count assertion accounted for selected policies only, not all control policy samples. The runner never started, so the independent-evaluation hypothesis remains untested. Preserve all freezes/amendments; retire M863 labels and do not repair/replay. Route M864 to a new three-family slate.


## 2026-11-22 — M863 disposition and M864 route

M863 stopped before its runner because the frozen work-count assertion failed; no algorithm data. This is an infrastructure-only disposition and does not advance/reset the substantive mechanism-family streak. Preserve all M863 freezes/amendments; retire labels and do not repair/replay. M864 compared Root support/QD, Belief particle support, and Search distributional backups. Select M865 Root support/QD diagnostic, with deterministic legal-root feasibility as a hard precondition, based on the M819/M821 support-omission signal. M740's QD was never tested due fixture infeasibility; this follow-up uses no M740 data, roots, or labels. No source collection or seed reservation yet.


## 2026-11-22 — M865 source feasibility disposition

Frozen v01 hash audit passed (13 inputs), focused tests passed 4/4, and the one-shot preflight exhausted 264 local seeds in 582.832s. It found 24 eligible roots but only three descriptor cells common to even/odd splits against the fixed 16-cell gate; no root snapshots or values were saved. Classify as source-feasibility failure, not QD falsification. Retire 8651001-8651264 and cancel uninvoked conditional labels 8652001-8653200; do not expand/relax/score. M865 is infrastructure-only and does not advance/reset the family streak. Next M866 three-family slate should address rare/narrow low-bag source feasibility using an independently justified mechanism.


## 2026-11-22 - M866 slate / M867 preregistration

After M865 source infeasibility, compared Data-policy population, Root constraint-synthesized reachable states, and Belief-mode coverage. Selected a fresh paired local source-coverage screen: four fixed Greedy/Heuristic seat profiles vs GG, equal 128 games/arm, 128 fresh shared initial shuffle seeds, descriptors only, 900s cap. M865 is not used as the control data. No source seed was invoked; run only after the complete v01 source freeze and focused checks.


## 2026-11-22 - M867 source-coverage disposition

All 256 paired games completed in 639.581s. Treatment (GG/GH/HG/HH, 32 each) had 1 parity-common descriptor cell vs control GG's 2; both unions contained the same four cells. Eligible counts 10/128 vs 9/128. Registered coverage gate failed. No public state, hidden rack, action, or value retained. Retire 8661001-8661128; do not extend or replay. This is adverse evidence for this source profile/budget only. M865 QD remains untested. Next M868 is a fresh three-family slate; no champion/default changes.

## 2026-11-22 - M865 post-run design correction and M868 selection

An independent tile-conservation audit found the M865 >=16 common descriptor-cell threshold impossible: board occupancy is fixed at 84/85 for bag 2/1; bag-1 hidden support has at most 8 worlds and bag-2 at most 36; with three play bands, at most 9 cells can occur. M740 shared that descriptor bound and >=16 threshold; its one-seed fixture failure is distinct. Preserve original artifacts/counts, but withdraw M865's low-coverage/source-feasibility interpretation and classify it as protocol/design failure. QD untested. M867's >=4 threshold was attainable, so its fixed-profile coverage failure stands, bounded to its population/budget.

M868 slate compared Root trajectory synthesis, Belief support compression, and Evaluation disagreement search. Select M869 seedless bounded goal-conditioned legal-trajectory witness prototype. Before any preregistration/data, inspect action/state APIs, enforce observation-limited decisions, independently replay histories, derive attainable descriptor support and freeze cap. See M-865_postrun_descriptor_bound_audit.md and M-868_three-family_slate.md.

## 2026-11-22 - M869 preregistration

Preregistered M869: evolve a small linear policy population restricted to the acting PublicView, archive policies by attained feasible root descriptor, and compare a frozen archive with Greedy on fresh paired held-out seeds. Descriptor support bound is nine; primary gate is >=3 parity-common treatment cells and +1 vs control. 64 discovery/32 held-out labels are reserved in the registration, but no implementation/test/game has run. Next implement isolated policy scorer/archive/collector, independently audit seed collisions, then source-freeze before focused tests and one execution. No strength claim/default change.

## 2026-11-22 - M869 pre-implementation structural refinement

Adversarial review rejected the initial global linear-ranker interpretation as too close to static policy mix and insufficiently goal-conditioned. Before code/data, Amendment 02 refines each genome into a public-bag-threshold switch between early tile-throughput and late board/leave ranking. Exact genomes, mutation/crossover, and clipping are fixed there. No hypothesis gate, seed, budget, or result changed. Implement the phase-conditioned program; policy API still accepts PublicView only.

## 2026-11-22 - M869 initial archive empty

V04 hashes all matched; focused tests 8/8 (8.36s). Runner completed 32 paired local discovery seeds / 64 games in 136.029s. Treatment initial eight phase-conditioned programs: 0/32 eligible roots. Greedy control: 2/32, in two different cells and parity halves; no parity-common cell. The registered empty-initial-archive stop applied; no children or held-out data, so the coverage gate is N/A. This rejects the frozen bootstrap initialization/budget only. It is unresolved whether the policy phase switch suppressed eligibility or 32 seeds were insufficient given 2/32 control. No positions/actions/values saved. Retire full range 8691001-8691096; do not inspect/extend/replay. M870 must slate at least three mechanism families and consider an independent, fresh bootstrap test. No champion/default change.

## 2026-11-22 - M870 slate

After M869's empty QD archive (treatment 0/32, Greedy 2/32), slate compared a direct Greedy-seeded policy archive (Root support), uncertainty-aware archive resampling (Compute allocation), and posterior/action-disagreement target states (Belief). Select the direct bootstrap because it changes the failed support mechanism and has the clearest causal prediction. M871 must use fresh seeds and a held-out coverage endpoint requiring offspring gain above same-budget Greedy, so seeding the archive alone cannot pass. M869 labels/results are retired and not reused. External mechanisms and limits are in M-870 slate. After M871 Root is streak 2; M872 must rotate.

## 2026-11-22 - M871 preregistration

Registered a fresh test of the M869 bootstrap diagnosis. Exact Greedy is the protected parent; eight offspring switch from Greedy to one of two late-phase public-view rankers at thresholds 7/14/21/28. Descriptor-cell archive fitness is the frozen Jeffreys posterior mean hit probability to account for unequal evaluation counts. 64 bootstrap, 32 paired mutation/control discovery, 64 held-out pairs; maximum 9 cells; gate >=3 treatment common cells and +1 vs control. No implementation or seed execution yet. M871 is second consecutive Root family; M872 must rotate.

## 2026-11-22 - M871 protocol disposition and M872 selection

M871 v02 used retired seed labels due to a source-to-preregistration schedule mismatch. The complete raw output is quarantined; no candidate result is admissible. Both the old and amended seed blocks are retired. Do not rerun, tune, or infer algorithm strength. M872 selects a seedless reservation-bound guard from Runtime, Belief, and Search alternatives; it must reject stale or duplicate seeds before game construction. See M871 disposition and M872 slate/preregistration.

2026-11-22 / M872 closed: reservation-bound seed guard passed 8/8 frozen focused tests in 0.23s; all five source hashes matched before/after. Seedless fixture proved stale schedule, wrong-stage/out-of-range, duplicate and consumed-on-factory-error rejection. This certifies only the isolated helper. No runner integration, game data, strength, or champion change. Root streak remains two.

2026-11-22 / M873 slate compared Belief active identifiability sampling, Search 1-PEG exact pre-endgame solving, and Compute anytime best-arm stopping. Select Belief active state selection because it directly addresses M840's low action-disagreement diagnosis without retuning its posterior. M873 must audit M840/M844 and existing symbols, preregister held-out posterior metrics, and integrate the seed guard before any game label. External source mechanisms and limitations are recorded in the slate. No seeds reserved.

2026-11-22 / M873 Tier 1 passed: six frozen hashes matched before/after; 12/12 finite-model tests in 0.19s. Independent MI/posterior oracles, hidden-rack marginalization, confounding control, and expected log-loss identity passed. No game seeds or Scrabble positions; no transfer/strength claim. Next assess reachable-state cost and design held-out active-vs-random transfer with M872 seed guard integrated before data.

M873's selected mechanism was narrowed before implementation by the prior-art audit: existing action-likelihood and rack posterior work is excluded. Tier 1 validates only exact `I(style; action | public context)` and rack-marginalized posterior arithmetic. It passed finite oracles; no Scrabble claim. The next step is a costed reachable-state feasibility design and fresh held-out active-vs-random transfer with M872 guard integration.

## 2026-11-24 - EX-257 disposition

EX-256's isolated delta-context construction gain did not transfer to eager priming in the complete synthetic serial reply schedule (geometric treatment/control 1.0150; preregistered target <=0.90). Exact move outputs/cache counts passed. Remove eager pre-priming from the opt-in search path and retain the delta helper only for test use. Do not remeasure this mechanism on the same synthetic workload. No strength/default/champion inference. The next strength route is fresh late selective depth after M796 host reliability and M815 rights scope clear; there is no currently identified asset-free integration candidate to substitute.
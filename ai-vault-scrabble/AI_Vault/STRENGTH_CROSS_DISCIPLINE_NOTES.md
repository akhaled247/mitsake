# Strength — cross-discipline notes (working)

Updated during autonomous P1 / OSS loop. Citations are informal; use for hypothesis generation only.

## 2026-10-17 — Runtime vs depth (CS / OR)

- **Observation:** EX-045 paired probe projected ~1935 s point (3157 s conservative) for depth-2 @ 2500 ms cap vs depth-1 control. Depth-2 uses Python rollout while depth-1 uses Rust `search_choose` — asymmetric cost, not just 2× ply.
- **Knob:** EX-047 lowers **only** treatment cap (1200 ms) — classic **anytime algorithm** trade: bounded deliberation (Russell & Norvig) vs value of deeper lookahead.
- **If SC-RUN still fails:** treat 1200 s ceiling as binding resource constraint; next levers are **same-depth cheaper rollouts** (rust depth-2, fewer trials on cap-hit only) not raising the ceiling.

## 2026-10-17 — OSS gap (game theory)

- Macondo HASTY prefix **−4.9** mean spread (EX-043) — small deficit vs wide CI; not a blowout.
- **Level-k / cognitive hierarchy:** modeling opponent as max-score one-ply (our default reply) may be **stronger** than HASTY in some positions and **weaker** in others; EX-036 `max_equity` reply hurt (−25.8 paired Δ) — opponent model is not monotone.
- **Implication:** beating OSS may need **move quality** (search depth, endgame) more than reply-model retuning on this lexicon.

## 2026-10-17 — POMDP framing

- Hidden opponent rack → Monte Carlo trials (already). **Policy:** root argmax over sampled futures.
- **Particle depletion:** fixed trials=4 may under-represent bingo replies; simulation budget (EX-044) failed runtime — budget must shrink elsewhere if trials rise.

## 2026-10-17 — Rust path vs OSS (systems)

- **EX-048:** Same champion *kwargs* as EX-043, but `SCRABBLE_ENGINE=rust` (D-R1-3): Macondo prefix **+11.5**, main **+24.1** vs **−4.9** in EX-043.
- **Interpretation:** Implementation constant moved the policy (faster/better rollouts), not the game-theoretic reply model. Like switching from interpreted to JIT’d MCTS in Go engines — same algorithm, different time budget per move.

## 2026-10-18 — Bag order and RNG (CS / simulation)

- Rust depth-2 initially used `HashMap` for simulated bag tiles; **iteration order is undefined**, so shuffle pools differed from Python `Counter` insertion order → **flaky** parity and wrong move ties (horizontal vs vertical equal-score plays).
- **Fix:** preserve `[(letter, count)]` vec from Python `unseen.items()` through draws (same discipline as CRN / reproducible MC).
- **Lesson:** In POMDP rollouts, **RNG parity requires structural parity**, not just matching seed — analogous to ensuring identical particle weights order in SMC.

## Internal reviewer persona (autonomous continue)

- **Feasibility:** Full depth-2 adoption unlikely under 1200 s paired study without rust depth-2 or halving trials.
- **Still worth:** EX-047 probe is cheap evidence on cap hypothesis; parallel **OSS re-baseline** on current rust champion costs ~5 min and measures north star directly.

## 2026-10-18 — EX-071 trials=8 vs heuristic (bias–variance)

- **SC-RUN passed** (~792 s conservative) but **prefix paired Δ −37.7** vs trials=4 control on seeds `20262131+`.
- **Stats:** More MC trials shrink variance of the rollout mean but not **model bias** (legacy one-ply utility). Harm is consistent with a sharper estimate of the wrong objective (cf. optimizing a misspecified reward in RL).
- **Contrast EX-068:** trials=8 helped vs **stochastic** Macondo level5 (opponent policy noise); hurt vs **deterministic** heuristic — opponent class matters for whether particle count is the binding limit.

## 2026-10-18 — S4 ladder identifiability (POMDP / game theory)

- **Observation:** Macondo Lua exposes `gen`+`commit` (HASTY-style static equity) but not `BestPlay(NO_LEAVE_BOT|LEVEL*)` on CGP (**EX-S4-BOT**).
- **Implication:** Ladder rungs beyond HASTY are **not measurable** under EX-043 fair protocol until π_o(s) is observable — same as estimating value against an opponent whose policy you cannot query in an MDP.
- **Decision:** **D-S4-BLOCKED** on rung 2+; **S4-TOP** for feasible default ladder = HASTY (**CLEARED**, EX-049). Elite/simming remain deferred per spec.

## 2026-10-18 — Track A CGP bot oracle (MDP policy query)

- **Fix:** External `BestPlay(bot_code)` on CGP restores **policy observability** for static bots (game-theoretic: you can simulate π_o before estimating win rate).
- **Policy collapse:** Without `leaves.klv2` for ENABLE1, `HASTY_BOT` and `NO_LEAVE_BOT` **BestPlay** coincide (both score-heavy); distinction vs ladder HASTY uses **Lua gen#1** ≠ **NO_LEAVE BestPlay** (A-6).
- **BestPlay(HASTY) ≠ gen#1** on ~14% smoke CGPs — different π paths; keep HASTY on Lua for continuity with EX-049.
- **EX-051:** Rung 2 prefix **significant_win** — empirical V^π high vs NO_LEAVE; not promotion.

## 2026-10-18 — HASTY_PLUS_ENDGAME modular controller (CS / hybrid systems)

- **Observation:** `HASTY_PLUS_ENDGAME_BOT` routes through `eliteBestPlay` but `HasSimming` is false, so `simmer` is never constructed; opening `unseen > 14` calls `simmer.Threads()` → panic.
- **Analogy:** Hierarchical controller (endgame module + MC rollouts) invoked without wiring the rollout submodule — like a options framework where the high-level policy calls a low-level skill that was never registered.
- **Decision:** **D-S4-HPEG** — skip ladder rung 3; static/level bots (10 ids) pass **A-8** `--fast-only` smoke. Simming rungs remain separate runtime gate.

## 2026-10-18 — Level-k + variance (EX-060 / EX-068 / EX-069)

- **EX-060:** `LEVEL5_PROBABILISTIC` vs depth-1 → **ambiguous** (+3.8 mean). Opponent mixes over candidate plays; our 4-trial MC estimate of V(s) has high variance (behavioral / POMDP: policy stochasticity on *their* side increases outcome entropy).
- **EX-068:** trials 4→8 raised mean to +39.9 but CI still crossed 0 — **variance reduction without bias correction** insufficient (standard MC: SE ∝ 1/√N).
- **EX-069:** depth-2 @ 1200 ms → **significant_win** (+70.8, CI lower +26.6). **Shallow lookahead** adds bias toward better replies vs stochastic level-k bot; EX-050 heuristic prefix still **NO_ADOPT** (+0.40 Δ) — ladder gain ≠ internal heuristic lift.

## 2026-10-18 — Simming data dependency (systems)

- Opening CGP smoke passes for `SIMMING_BOT`; multi-turn panels fail loading `strategy/default/leaves.klv2` for enable1.
- **Analogy:** Simulator π_o needs environment parameters (leave equity table) not shipped with lexicon kwg alone — partial MDP specification.
- **D-S4-SIMMING-DATA:** S4-TOP panels (EX-061–065) blocked until strategy files vendored.

## 2026-10-18 — ENABLE1 simming unblock (MDP terminal submodule)

- **Leaves:** No published `ENABLE1.klv2` on liwords CDN; vendor **NWL23** borrow (`vendor_macondo_enable1_leaves.py`) — same as Macondo’s relative-lexicon fallback.
- **KWG → text (2026-10-18):** Tournament words for `scrabble_engine` exported via DAWG root enumeration (`kwg_reader.py`); GADDAG root over-counts paths (MDP state-space blow-up analogy). NASPA text list is licensed separately; kwg export aligns engine words with Macondo panels.
- **Endgame:** At `bag=0`, `SIMMING_BOT` endgame path errors (`cannot determine alphabet from lexicon name enable1`). **Hierarchical fix:** `effective_cgp_bot_code` switches to `SIMMING_BOT_NO_EG` only when bag empty — options framework: terminal skill unavailable → fall back to registered submodule (cf. skill chaining in robotics).
- **Evidence:** EX-061 1-game smoke exit 0 after leaves + fallback (seed `20262041`, wall ~311 s).

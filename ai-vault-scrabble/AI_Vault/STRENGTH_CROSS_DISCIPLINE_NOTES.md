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

## 2026-10-18 — NWL23 HASTY vs CGP-bot spread (opponent oracle mismatch)

- **EX-092** HASTY (lua `gen` oracle): mean **−39.1**, ambiguous but near crushed.
- **EX-093–095** CGP `macondo-cgp-bot` rungs: large **significant_win** margins on same champion kwargs.
- **Hypothesis:** HASTY lua path exercises different move distribution / timing than `BestPlay` CGP bots; not interchangeable probes for “ladder position.” S4 **order** still keys off HASTY rung 1 — do not promote ladder head from downstream probe wins.
- **P0 guardrail:** EX-090 NWL23 heuristic panel mean **−8.5** vs ENABLE EX-070 **+4.0** — lexicon change moves internal baseline; Macondo court remains primary.
- **EX-097 / EX-098 (session 63):** Lua HASTY variance; depth-2 crushed on lua path.
- **D-NWL23-HASTY-ORACLE B (owner):** NWL23 formal rung 1 = `macondo-hasty-cgp`; **EX-099** is the clearing court (new seeds). Lua panels remain diagnostic only.
- **EX-100 (trials=8):** Formal CGP HASTY **crushed** (−50.3) vs EX-099 (−26.3) at trials=4 — mirrors EX-071 (trials hurt vs deterministic baseline) more than EX-068 (stochastic level5). **Hypothesis:** HASTY `BestPlay` is near-deterministic given rack; extra particles add cost without bias fix; blowout losses (−206, −148) suggest **reply/equity mismatch**, not MC variance alone. Do not repeat trials=8 on this rung.

## 2026-10-18 — Level-k reply alignment (EX-101–104)

- **Model bias:** Legacy rollout assumes max-score reply; `BestPlay(HASTY_BOT)` on NWL23 is equity-static — classic **wrong opponent model** in rollout MDP (cf. robust MDP with misspecified transition).
- **EX-101** `equity_minus_reply_score`: mean −24.6 (marginal vs legacy).
- **EX-102/103** `max_equity` reply: means **+28.8** / **+18.5** but wide CIs (high outcome variance; ~31 s/game wall).
- **EX-104** 20-game main: mean **−7.0** — **regression to mean**; two-prefix optimism is not sufficient for ladder advance (multiple-comparison / non-stationary luck).
- **Decision:** **D-NWL23-LADDER-HALT** — tasks N-20…N-25 closed; champion default unchanged. Resume needs new hypothesis (e.g. rust depth-2 @ capped ms with equity reply, or move-gen audit), not more `max_equity` replicates.

## 2026-10-18 — Rust rollout leave table (MDP misspecification)

- **Bug:** `SCRABBLE_ENGINE=rust` depth-1/2 rollout used `scrabble_native::evaluate::leave_value` placeholders while Macondo `HASTY_BOT` uses `NWL23.klv2` — same failure mode as wrong reward in RL / wrong transition model in robust MDP.
- **Fix (session 66):** Python fallback to klv2 rollout when klv2 on disk; then **Rust klv2 loader** (`init_nwl23_klv2`, cleared on non-NWL23 trie) so champion kwargs keep fast `search_choose`.
- **EX-105:** mean −18.1 vs EX-099 −26.3 (ambiguous). **EX-112** with full Rust klv2: −26.1 — no ladder clear.
- **Search vs static equity:** 6×4 rollout with `max_score` reply **overrides** top-equity lines; vs CGP HASTY this hurts (cf. level-k: opponent plays equity-1; our one-ply MC with score-greedy reply is inconsistent). `max_equity` reply remains high-variance (EX-113 −18.5).
- **Next hypotheses:** move-gen/scoring CGP audit; opponent-conditioned reply policy prereg; avoid multi-knob fishing on `max_equity` alone.

## 2026-10-18 — Equity-static root vs static opponent (EX-122)

- **POMDP / level-k:** When opponent plays fixed equity-1 (`HASTY_BOT`), our rollout with `max_score` reply is a **misspecified inner loop**; overrides harm more than help (cf. wrong best-response in Stackelberg games).
- **EX-121** dual candidate pool: mean **+5.1**, ambiguous — widens action set but insufficient alone.
- **EX-122** `equity_lead_floor=1e9`: prefix **significant_win** **+52.8** (CI lower **+2.4**). **EX-124** 20-game main mean **+53.4**, CI lower **−0.66** (ambiguous) — prefix advance per S4.
- **Code:** NWL23 `equity()` skips TW exposure when klv2; Rust mirrors via `klv2::is_loaded()`.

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

## 2026-10-18 — Nested search depth mismatch (game theory / CS)

- **Opponent:** `SIMMING_BOT` runs MC + optional negamax endgame (Macondo `eliteBestPlay` path).
- **Us:** depth-2 @ 1200 ms, 8 candidates — no nested MC. Classic **level-k vs best-response** asymmetry: we are not approximating their policy class.
- **Harness:** Macondo negamax requires **≥2 plies**; shallow endgame positions fall back to `SIMMING_BOT_NO_EG` (static equity best) — a **domain constraint** like minimum horizon in truncated MDP solvers.
- **EX-153 SC-RUN game 1 (pre-fix):** spread **+159** in 227 s — signal that EX-151 court may transfer; full panel still required.
- **Session 73 ladder:** EX-153 prefix **−72.2** crushed; EX-159 (1800 ms) and EX-160 (trials=8) SC-RUNs also crushed — **budget knobs alone** unlikely to beat nested MC; reply-model / pool amendments (EX-161+) are the plausible POMDP fix.

## Internal reviewer persona (autonomous continue)

- **Feasibility:** Full depth-2 adoption unlikely under 1200 s paired study without rust depth-2 or halving trials.
- **Still worth:** EX-047 probe is cheap evidence on cap hypothesis; parallel **OSS re-baseline** on current rust champion costs ~5 min and measures north star directly.

## 2026-10-18 — Level-5 probabilistic opponent (game theory / POMDP)

- Under equity-static court, spreads vs `LEVEL5_PROBABILISTIC` are **near 0** (EX-142 20g mean +6.9, 8–12).
- Removing `equity_lead_floor` → rollout chooses moves → **crushed** (EX-141 −47.7): one-ply `max_score` reply is a **misspecified opponent model** for this bot class.
- **Implication:** Ladder court kwargs are opponent-segmented — static-equity root works through level-4 prob; level-5 needs a **new hypothesis** (e.g. distributional reply, more MC trials, depth-2), not kwargs retune after EX-142.

## 2026-10-18 — EX-125/126 prefix variance (statistics)

- EX-125: mean **+45.5** but 95% CI lower **−6.6** (`ambiguous`) on n=10 — two losses (−135, −51) dominate SE.
- EX-126 confirm: mean **+103.5**, CI lower **+41.8** — same court kwargs, independent block.
- **Lesson:** Ladder gates use **paired game spreads**; high-skew opponents (myopic `NO_LEAVE`) produce **fat-tailed** margins. Sequential confirm is the preregistered fix, not kwargs retune. Analogous to **optional stopping** in clinical trials — first panel underpowered for CI width, not evidence of null effect.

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

## 2026-10-18 — EX-151/152 rung 12 clear (depth-2 + k=8)

- **Mechanism:** 2-ply rollout with **wider candidate support** (k=8) — search evaluates more equity-ranked actions before depth-2 MC; unlike `equity_lead_floor=1e9` static court.
- **EX-151:** mean **+58.7**, 95% CI **+23.0** to **+94.4** (`significant_win`).
- **EX-152 confirm:** mean **+82.8**, 95% CI **+6.4** to **+159.2** (`significant_win`).
- Panel-only court; not champion default without registry.

## 2026-10-18 — EX-147 L1 parity on level-5 loss CGPs

- Harvested search turns from EX-144–146 **loss** replays vs `LEVEL5_PROBABILISTIC`; Macondo `gen` rank-1 vs our top-equity move.
- **0** move-count failures; **1** strict placement mismatch with **0** equity delta (tie class — multiple optima, same value function).
- **Implication:** rung-12 block is unlikely pure movegen; L3 court (depth-2, no floor) is the preregistered next lever (EX-148).

## 2026-10-18 — Equity floor collapses search to static policy (EX-143 prereg)

- **Mechanism:** `equity_lead_floor=1e9` ⇒ non-equity rollout overrides never stick; depth-2 incompatible in `SearchAgent.__init__`. Effective policy = **argmax equity** over `candidate_pool` (not an MDP rollout solve).
- **Implication:** Ladder court knobs are **candidate_pool**, **candidates** count, equity model — not trials/depth under this court.
- **EX-143:** 20g main `equity_score_union` after EX-140 prefix +41.4 (ambiguous).

## 2026-10-18 — Equity-static root vs static opponent (EX-122)

- **POMDP / level-k:** When opponent plays fixed equity-1 (`HASTY_BOT`), our rollout with `max_score` reply is a **misspecified inner loop**; overrides harm more than help (cf. wrong best-response in Stackelberg games).
- **EX-121** dual candidate pool: mean **+5.1**, ambiguous — widens action set but insufficient alone.
- **EX-122** `equity_lead_floor=1e9`: prefix **significant_win** **+52.8** (CI lower **+2.4**). **EX-124** 20-game main mean **+53.4**, CI lower **−0.66** (ambiguous) — prefix advance per S4.
- **Code:** NWL23 `equity()` skips TW exposure when klv2; Rust mirrors via `klv2::is_loaded()`.

## 2026-10-20 — Nested MC confirm tree (session 75)

- **Opponent:** `SIMMING_BOT` runs internal MC + endgame; we use shallow depth-2 with union pool + optional trials/ms — **asymmetric sample complexity** (their hidden-state rollouts >> our fixed trial budget).
- **EX-171–173** on fresh seeds: best confirm **−14.1** (95% CI **−92.2** to **+64.0**); **EX-172** main 20g **−31.6** (**−87.7** to **+24.6**) — CIs always cross zero.
- **Implication:** Variance dominates; further ms/trials knobs without a new reply-model hypothesis are **low yield** (`D-NWL23-SIM-HALT-CONFIRM`). Next lever is **policy class** (rust depth-2 parity, distributional reply) not panel n alone.

## 2026-10-22 — Rung 13 explore closeout (sessions A–P / M-90–M-105)

**Synthesis:** `M-100_rung13_explore_synthesis.md`. Rung 13 remains **BLOCKED** — no 10g **`significant_win`** on the lead **EX-182** court (+15.3, CI crosses zero).

### Panel courts (mean spread, 95% CI)

| EX | n | Opponent | Mean (95% CI) | Read |
| --- | --- | --- | --- | --- |
| **EX-182** | 10g | simming | **+15.3** (−58.7 to +89.3) | **Lead court** (rust path) |
| **EX-184** | 20g | simming | **−20.6** (−68.2 to +27.1) | Main confirm — high variance |
| **EX-185** | 4g | simming | **+56.8** (+23.8 to +89.7) | 4g `significant_win`; **Python** depth-2 + `level5_mix`; **100%** depth-2 cap hits |
| **EX-186** | 4g | simming | **−29.8** (−154.3 to +94.8) | ms=1500 only — ambiguous |
| **EX-187** | 4g | simming-infer | **−34.3** (−94.7 to +26.2) | **Diagnostic** — do not ladder-clear |
| **EX-188** | 4g | simming | **+84.3** (−46.5 to +215.0) | `depth2_equity_gap_max=10` — **disables rust**; ambiguous |
| **EX-189** | 10g | simming | **+19.4** (−34.7 to +73.5) | EX-185 court confirm — **ambiguous**; 4g win did not hold |

### Mechanism / audit

- **Rust vs Python:** Union rust depth-2 (**EX-184**) had **0%** cap hits in main; **EX-185**/**EX-188** force Python rollouts via reply package or equity-gap gate — spreads are **not comparable** to EX-182 without labeling the search backend.
- **Cap pressure:** Opponent- and path-dependent (EX-187 infer: **54.5%** depth-2 cap hits vs EX-184 **0%**).
- **M-94 / M-101:** Simming loss replay pass rate **0.875** vs **0.90** bar — **FAIL**; L1 movegen unlikely primary simming loss story.
- **M-95 / EX-188:** Selective depth-2 skip when rank-1 leads rank-2 by >10 equity — shipped; strength unproven on rust court.
- **M-98:** Endgame asymmetry — our `solve_exact` vs Macondo negamax / harness `SIMMING_BOT_NO_EG` fallback.
- **M-99:** Offline reply calibration spec — no champion.

### Live vs dead vs owner-gated

| Bucket | Items |
| --- | --- |
| **Live panel kwargs** | **EX-182** lead; **EX-178** backup |
| **Dead / hold** | Bare ms/trials on EX-166 court; **EX-176** trials=12 **HOLD**; depth-1 `level5_mix` alone (EX-164 crushed) |
| **Owner-gated (ran)** | **EX-189** 10g **+19.4** ambiguous — do **not** promote EX-185 path over **EX-182** rust court |
| **Diagnostic only** | **EX-187** vs infer |

### POMDP / game-theory read

- **Nested MC asymmetry** (session 75 note) still binds: simming runs internal MC + EG; our court is shallow depth-2 with fixed trial budget.
- **EX-185** positive 4g under **full cap hit** suggests reply-model + fallback mix can move spread — but **effort allocation** (Python, cap-bound) differs from rust lead court; promoting without **EX-189** 10g or rust parity would conflate backends.
- **Do not** interpret EX-188 wide positive CI as adoption signal — n=4, Python-only, CI crosses zero on lower bound in standard ladder sense for 10g confirm.

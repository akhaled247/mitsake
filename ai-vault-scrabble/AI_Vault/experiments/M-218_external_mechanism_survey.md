---
title: M-218 external mechanism survey
agent_load: optional
---

# M-218 — External engine mechanism survey (S-BELIEF-SEARCH-CORE)

Date: 2026-10-26. Rev 5d166e3. Purpose: pick the first search-core package vs `macondo-simming` (rung 13).

## Macondo v0.13.8 (opponent; GPL-3.0 — mechanism borrowing only, no code copies)

- `SIMMING_BOT` = bot code 11; `SIMMING_INFER_BOT` = 13; no-EG variants 17/18. Ladder rungs 13/15 map to these. Source: https://github.com/domino14/macondo/blob/v0.13.1/gen/api/proto/macondo/macondo.pb.go
- Truncated Monte Carlo sim: sample opp rack from unseen, play out plies where BOTH sides play best STATIC play (score + leave equity), terminal value = spread + leave corrections. Deep dive: https://domino14.github.io/macondo/howitworks.html#monte-carlo
- v0.13.0 changelog: up to 4x faster sims; Bayesian rack inference (PR #480, https://github.com/domino14/macondo/pull/480); n-peg pre-endgame exhaustive solve; ~20% faster endgame. http://domino14.github.io/macondo/changelog.html
- Bayesian inference (rung-15 opponent): P(leave|play) ∝ P(play|leave) × P(leave); softmax over log-odds, tau=0.05, 20 s budget, 200 mini-sim iters, maxEnumeratedLeaves=750. https://www.cesardelsolar.com/posts/2026-04-26-bayesian-inference-scrabble/
- Simming bot handoff: pre-endgame (n-peg) + exact endgame solver inside its move loop.

## Quackle (GPL — mechanism reference)

- Simulator: batched sim over equity-ranked candidates; partial opp-rack inference input ("Specify partial oppo rack"). https://github.com/quackle/quackle/blob/master/computerplayer.cpp
- Endgame: exact solver with optimistic-bound pruning (EndgameMoveList::optimisticComparator). https://github.com/quackle/quackle/blob/master/endgame.cpp
- O'Laughlin on inference vs engines: valid inference tightens the posterior; engine opponents are the best inference targets.

## MIT Rust crate `scrabble` (pranavgundu, MIT — direct borrowing OK with attribution)

- https://crates.io/crates/scrabble — sim.rs: sequential halving over candidates (halve field per round, double iterations); per-ply move selection = max static equity (score + leave); terminal value = spread + own_leave − opp_leave; deterministic per-(round, iteration) seeds. https://docs.rs/scrabble/latest/src/scrabble/sim.rs.html

## Diagnosis against mitsake EX-182 court (evidence)

- Our rust depth-2 inner plies select reply AND counter by max SCORE (`generate_plays_best` = score incumbent; search.rs `depth2_trial_value`), and the value never charges the opponent's kept/post-draw rack. Macondo's sim selects inner moves by static equity and charges both leaves at the horizon.
- Consequence: rollouts systematically underestimate an opponent that keeps strong leaves (simming does) → root overvalues open/prep plays → late-midgame spread bleed. M-208: `rollout_max_equity_reply_match_rate` 4.55% vs max_score 0.0% vs actual Macondo replies.
- EX-205 owner ms-sweep (this session, read from `bench-external/EX-178-ms10000_20263701_10games.json`): cap 10000, all depth-2 trials full (1184/game), mean **−35.4** (CI −112.6..+41.8) vs EX-182 +15.3 at 1200 ms. More compute on the same model makes it WORSE → the rollout model is mis-specified, not starved. One-knob time fishing is dead (confirms D-NWL23-SIM-HALT-CONFIRM).

## Decision (feeds M-219)

First package = **depth-2 inner static-equity alignment** (rust-native, one named mechanism):
1. Inner reply + counter select by `score + klv2 leave(remaining rack)` instead of max score.
2. Terminal value adds `− klv2(opponent rack after post-reply draw)` (horizon leave correction, mirroring Macondo/crate-sim).
Not shipped: falsified margin weight (EX-198), offline reply-weight (M-209 HALT), more trials/ms (EX-205). Sequential halving parked for a later effort-allocation EX. Inference-style belief sampling parked until this model fix lands (rung-15 prep).

## Addendum (2026-10-27, source-verified by survey agent)

Corrections and confirmations against upstream source (Macondo commit `d69baf9`, Quackle `35e11bb`, Wolges `2452ea3`):

- **Confirmed the core mismatch:** Macondo's sim picks one opponent rack per iteration shared across all root candidates, inner moves use **best static equity** (`GenBestStaticTurn`), and the horizon value includes **both** leaves — the design EX-206 mirrored.
- **Opponent depth quantified:** the cgp court wrapper sets `MinSimPlies: 5` and `UseOppRacksInAnalysis: true` — Macondo sims ≥5 plies, up to 100 roots, with `Stop99` early stopping (check every 128 iters, ceiling `2000 + 625×plies`, UCB/LCB pruning after ≥128, similar-root pruning at 750). Our court: depth-2, k=12. Also: **the opponent's sims see our true rack.**
- **Provenance corrections:** the MIT `scrabble` crate's declared GitHub repo 404s — cite the [published crate](https://crates.io/crates/scrabble/0.1.0), not the repo. Quackle's rack-inference block is a **TODO**, not an implemented posterior (only partial-rack input exists).
- **MIT borrowable mechanisms (Wolges, `scrabble` crate):** lane-cached reply regeneration (only rows/columns touched by the root's footprint re-gen opponent replies) and **paired-world best-arm racing** (common-random sampled worlds cloned per candidate; schedule `12×4 → 6×4 → 3×8` = 96 trials). Our EX-209 SH already shares sampled racks across survivors per round; the refinement is the 3×8 final round + updating stats only after complete batches.
- **Phase routing parity target (rung 14+):** Macondo goes exact-endgame at unseen ≤ 7, 1-PEG at 8, rollout-to-unseen at 9–14. A one-in-bag enumerator (1-PEG-lite) is the next phase-specific mechanism for our court; full Bayesian inference is NOT top-two under 1200 ms (upstream budgets 20 s/turn).

## Addendum (2026-10-27, EX-220/221 disposition and next mechanism)

- EX-220's complete-world pairing and EX-221's expanded exact endgame were both crushed. EX-221's per-game diagnostics show the worst screen loss (−189) had **no exact solve**; another game lost −85 despite a 517k-node exact solve. The expanded route did not address the dominant early/midgame failure. A replay of the worst-loss seed began at −68 and conceded an 87-point opponent bingo on turn 2. Its final exact solve took 7.76 seconds at 146,691 nodes after the deficit was established. Do not widen exact endgame again without a hard resource bound and evidence that pre-endgame positions benefit.
- Macondo PR [#480](https://github.com/domino14/macondo/pull/480) describes Bayesian importance weighting of opponent-rack hypotheses by `P(observed play | rack)`, with a softmax likelihood built from a mini-sim and cumulative-weight sampling. The rack prior is already hypergeometric, so the prior must not be multiplied a second time. It also deduplicates inferred racks by sorted leave. This is a mechanism reference only; Macondo is GPL-3.0 and no code is copied.
- Macondo PR [#531](https://github.com/domino14/macondo/pull/531) records a reproducible inference replay harness and a calibrated static-leave imputation for six-tile leaves. Its diagnostics distinguish a posterior ranking error from proposal coverage failure, and its reported findings warn that exchange observations need their own transition model. This suggests a new generation: maintain a public-history-conditioned posterior over the opponent's current rack and residual refill tiles, validate posterior calibration on replayed public actions, and only then feed weighted worlds into Rust search. Do not simply tune `leave_weighted_rack_sample`; that would repeat an exhausted marginal-weighting family.

## Addendum (2026-10-28, EX-222 disposition and win-probability objective)

Read from the local Macondo tree `.tools/macondo-src` (GPL-3.0, mechanism only):

- `Simmer.WinningPlay` sorts by mean win probability, then by mean equity when win probabilities are indistinguishable (`winPctSortEpsilon` 1e-9, or both above 0.995, or both below 0.005). Equity is recorded as `(final_spread - initial_spread) + leftover`, but it is the tie-break, not the sort key.
- Each iteration's win probability comes from absolute spread plus leftover and `tiles_unseen = bag + opponent rack`. Even ply counts flip the lookup because the opponent is to move. Game-over or zero unseen tiles is a hard 0 / 0.5 / 1.
- Inner plies are still `bestStaticTurn`. That selector was already tested as `equity_select` / `static_equity` (EX-206 crushed, EX-207 ambiguous) and as stochastic top-K (EX-215/216, no clear). Do not make it the next primary knob.
- EX-222's confirm is ambiguous at **+5.2** (95% CI **−28.5 to +38.9**). Mean ESS was about 140 of 256, so the public-play likelihood did not concentrate. A temperature retune is not the next package.
- Lambda's `UseOppRacksInAnalysis: true` is not what `ai/bot/elite.go` uses for the shell simming config (`shell.go` sets it false). The cgp helper's flag was not re-verified in this pass. Do not give mitsake the opponent's hidden rack.
- BestBot's public write-up (https://blog.woogles.io/posts/2025-05-04-the-mathematics-and-algorithms-behind-bestbot/) uses the same truncated Monte Carlo family, at least 5 plies, and a win-percentage model. Five-ply equity rollouts were already crushed here (EX-213).

**Next package (EX-223):** rank the existing depth-2 trial values by a fixed normal-cdf win probability of the absolute margin. No Macondo win-percentage table is copied. Constants are frozen in the preregistration.

## Addendum (2026-10-29, EX-224)

Source facts: [Quackle's original AI explanation](https://people.csail.mit.edu/jasonkb/quackle/doc/how_quackle_plays_scrabble.html) evaluates a candidate through an opponent reply and our counter; inner selection is static. [Richards and Amir, Opponent Modeling in Scrabble](https://eyalamir.ai/wp-content/uploads/2023/01/scrabble-ijcai07.pdf) motivate public-action inference and explain the computational approximation. Local mitsake EX-222 reconstructs a particle posterior from the last transition rather than recursively carrying a full history posterior. Sharpening that likelihood alone is too close to the closed package.

New package: deterministic counter-search inside reply selection. Generate three high-score replies, search our immediate counter against each using one shared sampled refill, then select the opponent reply minimizing counter-score minus reply-score. Unlike EX-215/216, no probability distribution chooses among replies; their consequences are searched. Unlike EX-213, the path is still reply/counter, with branching inside opponent selection. This is an original bounded minimax extension of the Scrabble simulation mechanism. It targets replies that deny our bingos. Known risks: strategy fusion from giving the simulated opponent the sampled refill, and more cap fallbacks. No GPL code or external data copied. Freeze width three in EX-224; no post-panel width tuning.

Harness verification: wrapper `mitsake/cmd/macondo-cgp-bot/main.go` sets `UseOppRacksInAnalysis=true`, but `MacondoAgent` exports CGP via `game_to_cgp` with its default `hide_opponent_rack=true`. Therefore the wrapper flag alone does not establish that the opponent sees mitsake's actual hidden rack. Do not repeat the earlier addendum's unconditional true-rack claim.

### Terminal transitions found during the frozen EX-224 confirm

Local Macondo source commit `d69baf9821d3a954c6da968e5daca20d8e20f07d`, `montecarlo/montecarlo.go` `simSingleIteration` loop: moves use the game transition engine, and the inner-ply loop stops once play state is no longer PLAYING (near line 1050). GPL mechanism only; no code copied. Mitsake's existing Rust/Python depth-2 trial loops lack an equivalent terminal stop. The Python legacy loop also gives opponent refill priority over our root refill; EX-224 reserves our root refill but still lacks terminal stopping.

Independent rules witness `M-232_terminal_transition_witness.py/.json` reconstructs a legal 100-tile, two-blank last-tile refill branch. COOEES 19 draws I, then MALTOSE 81 goes out with a 26-point settlement: root-player spread delta -88. Python legacy trial returns -39.176, an optimistic discrepancy of 48.824. Game.apply rejects a geometric RIFELY 40 after the go-out. Native numerical regression remains pending; source inspection establishes the same absent terminal checks, not its exact numerical error. This motivates a legal-state transition package (root refill priority and stopping/settlement at any ply), rather than an EX-014 root-only scalar bonus or another exact-EG threshold increase. No strength conclusion follows from this witness; current panel stays frozen.


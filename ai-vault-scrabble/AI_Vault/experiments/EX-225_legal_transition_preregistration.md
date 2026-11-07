---
title: EX-225 legal-state rollout preregistration
agent_load: optional
---

# EX-225: rules-correct sampled transitions

Registered after the EX-224 disposition and after reserving seeds in `docs/plan/benchmark-seeds.md`, at HEAD `24f491e` plus the uncommitted EX-224 code. Rung 13 remains blocked.

Hypothesis: the depth-2 rollout misprices last-tile draws and go-outs because it approximates refill order and continues hypothetical play after a terminal move. A legal-state transition kernel should remove these systematic trial-value errors and improve spread against `macondo-simming`. The observed B-006 witness is a numerical Python legacy discrepancy, while the existing Rust `GameSnapshot` matches the independent rules oracle; native rollout numerical regression was required before implementation and is now recorded in the B-006 witness. This is a search-state mechanism, not a claim that match scoring is wrong.

Single primary intervention: add opt-in `search_depth2_transition=legal_state` to the Rust depth-2 trial driver. For each sampled world, form a `GameSnapshot` with true public board/scores/turn/zero count/end mode, our known rack, sampled opponent rack and uniformly shuffled residual bag. Apply root, opponent reply, and our counter through `apply_play`/`apply_pass`. Refill occurs after each legal play in turn order. Stop at any terminal state and use the settled score difference; never generate or value a counter after game over. On a nonterminal depth horizon, retain the existing leave correction on the retained rack before any next draw. Cap fallback uses the same legal root transition and terminal settlement. Keep raw-score move ordering, max-score opponent reply, root candidate pool and score-sacrifice guard unchanged. No extra known-rack solver or inference change in this package.

The public view already carries `scores`, `player`, `endgame_mode`, and `consecutive_zeros`; the current native depth-2 binding passes only initial spread. Thread these public fields into the opt-in kernel. The six-item native result tuple remains stable. Use the independent Python `Game.apply` oracle and the existing native `GameSnapshot` core to check transition values; a diagnostic-only native entry point was added after preregistration and measured the old trial at -39.176 versus -88 under both rule engines, a 48.824-point discrepancy.

Court: Rust, depth 2, cap 1200 ms, candidates 12, trials 8, `equity_score_union`, `search_depth2_inner_eval=score`, max-score reply, legacy utility, spread objective, uniform rack model, exact endgame threshold 6, current score-sacrifice guard. No EX-222 temperature, EX-223 win-probability parameter, EX-224 reply-width, or threshold retune. Flag default-off until a significant-win confirm supports promotion.

Seeds: screen `20264006`–`20264010`; if not crushed, confirm 20 games `20264006`–`20264025` including the screen prefix; independent hasty-cgp guardrail `20264026`–`20264030`. Screen never clears. Crushed screen means mean <= -40 or score_rate <= .15. Confirm significant_win requires mean >= +8 and CI95 lower > 0; significant_loss requires mean <= -8 and CI95 upper < 0; otherwise ambiguous. No reseeding after results.

Required gates: pre/post full pytest from `mitsake` in the existing venv, with no Macondo work concurrently; release maturin build with `VIRTUAL_ENV` set; independent Python `Game.apply` oracle tests of root/reply/counter go-outs, last-tile refill priority, nonterminal refill, scoreless endings, and cap fallback. Run 5g screen, eligible 20g confirm, fresh guardrail, matching timelines, and write JSON/results with mean/CI95, score rate, cap-hit, exact/posterior diagnostics, git/dirty provenance, exact CLI, and 3–5 loss patterns. Any timeout consumes its block.

Provenance: local Macondo v0.13.8 GPL `montecarlo/montecarlo.go` `Simmer.simSingleIteration` terminates simulated plies when the game state leaves PLAYING. Mechanism and attribution only; no GPL source or tables copied. Mitsake's own `game.rs` transition kernel supplies the implementation.

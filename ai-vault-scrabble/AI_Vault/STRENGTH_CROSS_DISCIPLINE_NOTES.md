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

## Internal reviewer persona (autonomous continue)

- **Feasibility:** Full depth-2 adoption unlikely under 1200 s paired study without rust depth-2 or halving trials.
- **Still worth:** EX-047 probe is cheap evidence on cap hypothesis; parallel **OSS re-baseline** on current rust champion costs ~5 min and measures north star directly.

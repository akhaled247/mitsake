# EX-240 preregistration: terminal full-game rollouts at matched exploration budget

## Hypothesis

The EX-182 depth-2 horizon often misses opponent scoring sequences and terminal endgame effects. Evaluating candidate moves by complete-game determinizations can expose those consequences directly. At the same per-decision exploration cap, a set of full-game rollouts using the same native static-equity policy for both sides will choose moves with stronger terminal spread than the EX-182 depth-2 reference at the same cap.

This is an exploration experiment. EX-223's fitted win-probability transform of legacy depth-2 values is not repeated; EX-240 uses terminal game spread from complete playouts.

## Intervention package

Add opt-in `search_complete_game_rollouts`. The package:

1. Generates the usual EX-182 12-root `equity_score_union` candidate set.
2. For each root candidate, samples the opponent rack uniformly without replacement from unseen tiles, independently shuffles the residual bag, applies the root move, then simulates both players through terminal play using the Rust static-equity best-move policy. No actual hidden rack or private information is exposed to search.
3. Allocates up to eight complete playouts per candidate, round-robin across all 12 candidates, until a **6000 ms** per-decision cap. Incomplete playouts do not contribute. Select the candidate with the highest mean terminal spread only when every candidate has at least one completed rollout; if any candidate has no completed rollout at the deadline, fall back to the highest-ranked static-equity root candidate for that decision.
4. Leaves champion defaults unchanged and records completed rollouts, incomplete rollouts, terminal outcomes, and elapsed compute.

Do not enable PUCT, RAVE, antithetic pairing, posterior inference, parallel workers, or other optional search mechanisms. The control is the unchanged EX-182 depth-2 policy with the same 6000 ms cap, 12 candidates, `equity_score_union`, and 64 requested trials. Treatment requests 12 candidates and eight full-game rollouts per candidate under the same 6000 ms cap. Compare the two policies under the same compute ceiling and report actual mean compute per decision for each. Official promotion remains on the EX-182 1200 ms court.

## Registered panels and seeds

Seed blocks were entered in `docs/plan/benchmark-seeds.md` before this preregistration:

- Treatment screen, `macondo-simming`: 5 games, `20264381`–`20264385`.
- Matched-compute EX-182 control screen: 5 games, `20264386`–`20264390`.
- Treatment confirm: 10 games, `20264391`–`20264400`.
- Matched-compute control confirm: 10 games, `20264401`–`20264410`.
- Treatment diagnostic guardrail, `macondo-hasty-cgp`: 5 games, `20264411`–`20264415`.

The treatment and control confirm together form the capped 20-game exploration comparison. Use fresh seeds for any later candidate-lock or formal promotion panel. Same-seed timelines are required for every panel completed.

## Analysis and gates

- Report each arm's mean spread, 95% CI, score rate, actual mean per-decision compute, completed/incomplete playout counts, cap-hit/fallback counts, and opponent wall/compute diagnostics.
- Primary comparison is independent-arm `treatment mean − control mean`, with a 95% Welch interval from the two registered confirm arms. A positive exploration signal requires difference **≥ +8** and interval lower bound **> 0**. This is discovery evidence only and does not clear a rung.
- A 5-game screen is crushed under the existing screen rule (mean `<= -40` or score rate `<= 0.15`). Stop the confirm only for a correctness failure, a crushed treatment screen, or a treatment that cannot complete any full-game rollout. Otherwise complete the registered 20-game comparison within its 4-hour wall cap.
- If a complete-game rollout returns no completed value before the deadline, use the registered EX-182 per-decision fallback and count it. If any candidate is missing completed terminal outcomes at deadline, do not rank from a partial best-only set; fall back for that decision.
- The guardrail is diagnostic non-collapse only. No exploration result is a ladder clear. Any candidate for promotion must be frozen and tested on fresh seeds at the official EX-182 1200 ms court under the existing significant-win gate.
- A panel stopped at a wall cap is incomplete and provides no strength inference. Do not reuse any registered seed.

## Quality gates and provenance

The unchanged pre-implementation code baseline passed full pytest: **447 passed, 1 skipped in 395.68s** (2026-10-31, `ai-vault-scrabble/.venv`). Use focused correctness tests for complete-game tile conservation, legal transitions, terminal scoring, candidate fairness and deadline fallback; Rust/Python parity where applicable; release build; focused Python tests; then the full project pytest gate before any panel. Preserve all automated quality floors. No full pytest may run during a Macondo panel.

Sources: Sheppard, [“World-championship-caliber Scrabble”](https://doi.org/10.1016/S0004-3702(01)00166-7); Richards and Amir, [“Opponent Modeling in Scrabble”](https://ijcai.org/proceedings/2007/239); Zook et al., [“Monte-Carlo Tree Search for Simulation-based Strategy Analysis”](https://www.fdg2015.org/papers/fdg2015_paper_08.pdf); and [Macondo design notes](https://domino14.github.io/macondo/howitworks.html). Macondo source is GPL and used for mechanism study only. The complete-game rollout implementation will be original; no source or data tables are copied.

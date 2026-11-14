# M467: Matched-budget bounded-PVS Macondo exploration screen

## Question and hypothesis

Does bounded exact root PVS mode 13 turn the replicated small-endgame completion benefit into better whole-game performance against Macondo at equal clocks? Hypothesis: it increases completed exact-endgame decisions without reducing move quality, so paired game spread is not meaningfully worse than bounded mode 0.

## Arms

- **Control:** `SearchAgent` Rust depth 2 with bounded exact solver root mode 0.
- **Treatment:** identical settings with bounded exact solver root mode 13 (root PVS).
- Both arms preserve the last completed exact root action, matching M466's bounded-solver procedure. Both use the same frozen 1,200 ms total Mitsake decision deadline and the same EX-182-compatible search settings: 12 candidates, 8 trials, `equity_score_union`, max-score reply, legacy utility/transition, uniform rack model, spread objective, and exact endgame threshold 6. The completed-action behavior is common to both arms and is part of this screen's matched bounded-search configuration.
- Opponent: `macondo-simming`, Macondo v0.13.8 with the NWL23 k-way lexicon and CGP protocol.

## Seeds and budget

Five paired games on fresh seeds `20268125-20268129`, using the identical seed and seat schedule in both arms. Run one five-game panel per arm. Total cap: 7,200 seconds (2 hours), including both panels and audit. No retries or replacements. Record Mitsake and Macondo per-move compute from turn telemetry. Each Mitsake decision is capped at 1,200 ms in both arms.

## Measures and screen decision

Primary descriptive measure: paired treatment-minus-control final spread for each seed, mean and range. Also report win/tie/loss, illegal moves, game completion, exact-eligible decisions, exact completions/fallbacks, exact nodes, actual per-move compute, and total decision time.

Correctness/budget hard gate: all games complete without illegal moves or harness failure; mean total Mitsake decision time is within +/-5% between arms; per-decision Mitsake deadline remains 1,200 ms. Mechanism gate: among eligible exact decisions, treatment exact-completion count is not lower than control and treatment has at least one additional completion; if fewer than five eligible exact decisions occur across the matched panels, label the mechanism exposure insufficient.

Advance to a separately preregistered 20-game exploration confirmation only if all hard gates pass, treatment-minus-control mean spread is greater than -40 points, and mechanism exposure is sufficient. Otherwise stop this candidate line or record why the screen is inconclusive. Five games cannot establish strength and do not clear any Macondo ladder rung.

## Promotion boundary

No production default, champion, or official EX-182 court change. A favorable screen can only justify a locked 20-game exploration confirm under the project cap; rung-13 promotion still requires the existing frozen EX-182 significant-win court.

## Reproduction

After wiring and freezing the opt-in parameter, run control and treatment with `mitsake/scripts/ex043_macondo_panel.py`, `--games 5`, `--base-seed 20268125`, `--macondo-opponent macondo-simming`, `--search-rollout-depth 2`, `--search-total-decision-deadline-ms 1200`, 12 candidates, 8 trials, and telemetry output. Control uses `--search-exact-endgame-root-order 0`; treatment uses `13`. Both pass `--search-exact-endgame-keep-completed-action`. Preserve raw panel JSON and per-turn JSONL.

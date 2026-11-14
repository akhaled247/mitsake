# M471: Warmed equal-budget bounded-PVS Macondo screen

## Question and hypothesis

Does bounded exact-endgame root PVS mode 13 retain its replicated endgame completion benefit in whole-game play against Macondo when both arms obey the official 1,200 ms per-decision limit? Hypothesis: mode 13 yields at least one additional exact-endgame completion without a non-crushing mean-spread result, under equal clocks and compute settings.

## Arms

- Control: Rust SearchAgent depth 2, exact endgame root order 0.
- Treatment: identical agent with exact endgame root order 13.
- Both arms: 12 candidates, 8 trials, `equity_score_union`, max-score reply, legacy rollout utility and transition, uniform rack model/allocation, spread objective, exact threshold 6, keep last completed exact root action, rollout cap 1,200 ms, total decision deadline 1,200 ms, decision reserve 300 ms.
- Both arms explicitly warm the native bridge and NWL23 trie before game timing using `--search-warmup-native`; report warmup milliseconds separately.
- Opponent: `macondo-simming`, Macondo v0.13.8, NWL23, CGP `SIMMING_BOT`.

## Seeds, pairing, and resource cap

Five fresh paired seeds `20268136-20268140`, identical seeds and seat schedule in each arm. One five-game panel per arm. Combined wall-time cap is 7,200 seconds for both panels and their output checks; no retries or replacements. Capture per-turn Mitsake rack/board, elapsed decision time, and per-game SearchAgent diagnostics. Report Macondo decision compute and warmup separately.

## Gates and interpretation

Correctness/budget hard gates: all ten games complete, no illegal moves or harness failures, every measured Mitsake decision <=1,200 ms, and mean aggregate Mitsake decision time per game within +/-5% between arms.

Mechanism exposure: at least five exact-eligible decisions across panels, with treatment exact-completion count >= control and at least one additional completion. Outcome screen: treatment-minus-control mean final spread > -40 points. Proceed to a separately preregistered 20-game exploration confirmation only if all gates pass. Otherwise stop or record the specific failed/inconclusive gate.

Five games are exploratory only and cannot clear a ladder rung. No strength claim follows from a pass. No production default, champion, or EX-182 change is authorized.

## Reproduction

Run the frozen supervisor `mitsake/scripts/m471_macondo_screen_supervisor.py` with `--seed 20268136 --games 5 --macondo-dir .tools/macondo-v0.13.8 --output-dir ai-vault-scrabble/AI_Vault/experiments/M-471-panel`. It invokes `ex043_macondo_panel.py` once per arm with the identical frozen settings; only `--search-exact-endgame-root-order` differs (0 vs 13).

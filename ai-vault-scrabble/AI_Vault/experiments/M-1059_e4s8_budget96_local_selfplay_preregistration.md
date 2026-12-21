# M1059 preregistration: E4+S8 budget96 local self play

**Status:** registered before gameplay. Exploratory local comparison only; not an official Macondo rung panel or champion adoption test.

## Question and configurations

Does the currently runnable M595-style `equity4_score8_budget96` native Rust package score more wins/draws than the production champion in direct NWL23 self play? M595 historically cleared the absolute rung-13 gate, while M598's capfill comparison was inconclusive and M672's 20-pair champion-relative comparison was also inconclusive. This is a fresh, small local screen; historical outcomes will not be pooled.

Candidate: Rust `SearchAgent`, 12 requested candidates, 8 requested trials, `equity4_score8_budget96`, rollout depth 2, 1200 ms depth-2 cap, `max_score`, legacy utility, uniform rack/allocation, spread objective, exact endgame threshold 6, existing score-sacrifice guard. Control: current champion settings, Rust, depth 1, 6 candidates x 4 trials, `equity`, same lexicon, rules, seed, and guard. Both have the same 1200 ms maximum available per decision; the cap is a depth-2 rollout cap and is not expected to bind depth 1. Actual per-side decision wall and whole-game wall will be reported; differences in realized time are not hidden.

## Games and measures

Use fresh NWL23 `Game` seeds **20301517-20301521**. For each seed, play two complete games from identical initial state: candidate as player 0, then candidate as player 1. Reinitialize both games from the same seed for seat swaps. Use independent deterministic search RNG seeds per player identity and cluster. One thread, current local native build, WESPA double end condition. Persist one progress JSONL record after each complete game, including seed, candidate seat, terminal status, score/spread, turns, each side's charged decision wall, and candidate depth-2 full/fallback work. Never retry or replace a game.

Primary descriptive measure: candidate W/D points (win=1, draw=0.5, loss=0), reported with counts and five seat-swapped cluster results. Supporting measures: candidate-minus-control game points and spreads, per-side aggregate search decision wall, whole-game wall, completed depth-2 work, legal/terminal coverage. **No inferential strength or promotion claim at n=5 clusters.** Gate for a usable screen: all 10 games terminal and legal with exact seed/seat coverage, no runtime errors, durable records, and native package activation in the preflight. If integrity fails, report and stop; do not replace or reinterpret partial games.

## Freeze and execution

Freeze current source, native extension, lexicon identity, package kwargs, and runner before the first game. Run only the frozen runner once. No M1038 invocation or modification. The result can guide a separate loss replay and prospective larger comparison; it cannot change defaults.

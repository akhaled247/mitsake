# M1060 preregistration: E4+S8 budget96 local self play

**Status:** registered before gameplay and after the M1059 launch failure. M1059 stopped at Python import before constructing a game; seeds 20301517-20301521 are retired, with no gameplay/outcomes and no reuse. This is a fresh one-shot attempt under the same substantive hypothesis, not a repair or rerun of M1059 seeds.

## Question and configurations

Does the currently runnable M595-style `equity4_score8_budget96` native Rust package score more wins/draws than the production champion in direct NWL23 self play? Historical M595 rung clearance and M672 inconclusive champion-relative results are context only and will not be pooled.

Candidate: Rust `SearchAgent`, 12 requested candidates, 8 requested trials, `equity4_score8_budget96`, rollout depth 2, 1200 ms depth-2 cap, `max_score`, legacy utility, uniform rack/allocation, spread objective, exact endgame threshold 6, existing score-sacrifice guard. Control: production champion settings, Rust, depth 1, 6 candidates x 4 trials, `equity`, same lexicon/rules/guard. Both have the same 1200 ms maximum available per decision; the cap is a depth-2 rollout cap and is not expected to bind depth 1. Report actual decision and whole-game wall by side.

## Games and interpretation

Use fresh NWL23 `Game` seeds **20301522-20301526**. Each seed creates two games from identical initial state, with candidate in player 0 then player 1. Keep agent RNG seeds attached to engine identity across the pair. Five clusters, ten games, one thread, WESPA double end condition. Persist and flush one JSONL record after every completed game, including seed, seat, terminal status, score/spread, turns, per-side decision wall, whole-game wall, and candidate root work. No retries or replacements.

Primary descriptive measure: candidate W/D points (win=1, draw=0.5, loss=0.0), with counts and cluster outcomes. Supporting measures: mean spread, per-side search wall, whole-game wall, completed candidate root trials, and legality/completion. **No inferential strength or promotion claim at five clusters.** Usability requires all ten legal terminal games, exact seed/seat coverage, zero runtime errors, complete durable records, and native package activation. Any failure retires this block without replacement.

## Freeze

Freeze the corrected one-shot runner, current engine sources/native extension, NWL23 lexicon, settings, and seeds before invocation. The M1059 seed block remains retired. M1038 remains held and untouched. This local exploratory result may guide loss replay and a separate larger comparison; defaults remain unchanged.

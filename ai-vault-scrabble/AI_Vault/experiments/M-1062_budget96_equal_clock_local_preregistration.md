# M1062 preregistration: equal game-clock E4+S8 verification

**Status:** registered prospectively after M1061 stopped for runner overhead. M1061's seed block is retired; its one completed record and all criteria are preserved, not pooled or used for tuning. M1062 retains the exact M1061 candidate/control, 15,000 ms cumulative clock per side/game, timeout-forfeit rule, 20-cluster W/D analysis, legality/coverage checks, and replay selection. Only runner execution changes: remove repeated full-game deep copies; actual `Game.apply` validates every move that is played, while a selected move after clock expiry remains unapplied and is recorded as such. The M1061 first outcome is not used in this screen.

## Question and frozen arms

Independently verify the current native M595-style `equity4_score8_budget96` package against the registered production champion in NWL23 local self play. Candidate: Rust, depth 2, 12 requested roots x 8 requested trials, E4+S8 budget96, 1200 ms rollout cap, max-score reply, legacy utility, exact endgame threshold 6. Control: registered Rust depth-1 champion, 6 roots x 4 trials, equity pool, same rules/lexicon/guard. Both receive the same cumulative **15,000 ms game clock per side per game**. M1060 candidate search wall was 3.36–10.28 s/game (mean 6.27 s); the cap provides headroom over that observed workload. There is no per-game cap tuning after launch.

After each `choose`, charge its full monotonic wall time. If elapsed is >= remaining time, award the game to the other side immediately by clock forfeit and do not apply the chosen move. The clock rule is identical for both players. Report clock overrun and actual wall separately.

## Design, primary outcome, and integrity

Use fresh seeds **20301547-20301566** for **20 seat-swapped clusters / 40 games**. For each seed, reinitialize both games from the same initial state, with candidate as player 0 then player 1. Candidate identity retains the same deterministic search RNG seed across the pair. One thread, NWL23, WESPA double.

Primary: candidate W/D score rate (win=1, draw=.5, loss=0), two-sided 95% percentile bootstrap CI resampling paired clusters, **20,000** replicates with fixed bootstrap seed **10620061**. Report all cluster rates, W/D/L, and forfeits. Supporting: completed-game spread (forfeits excluded and separately listed), per-side charged clocks, whole-game wall, full/fallback depth-2 trials, cap hits, and per-decision timing. Freeze analysis before play; no default/promotion change from this exploratory local panel.

Persist every acting player's legal pre-move public view (board, acting rack, scores, bag count, opponent rack size, combined unseen multiset), selected action, elapsed/remaining clock, applied/forfeit status, and root/trial telemetry. Never write the hidden bag/opponent-rack split. Flush one complete game JSONL record after each game. Require exact 40-game seed/seat coverage, legal applied moves, all games terminal or adjudicated by the clock rule, and at least two visited roots on >=90% of candidate decisions with at least two admitted roots. Freeze replay selection before value analysis: up to three highest-cost candidate decisions from candidate-loss games, including a final pre-forfeit decision, plus three ordinary controls nearest the median candidate decision wall from non-loss games; verify no hidden/future state.

Before seed reservation: corrected runner CLI/import, bytecode compilation, synthetic-only clock boundary and independent-side accounting, public-view schema, native activation with >=2 roots, and legal synthetic candidate/champion moves must pass. Then freeze sources/native/lexicon/settings and reserve the fresh block. M1060 is preserved; M1038 remains held and untouched.

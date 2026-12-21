# M1061 preregistration: equal game-clock E4+S8 verification

**Status:** prospective local competitive verification. No game seeds are reserved or invoked until the synthetic-only pilot passes import, native activation, clock arithmetic, and trace privacy checks.

## Hypothesis and arms

Independently verify M1060's promising small-sample result for the current native M595-style `equity4_score8_budget96` package against the registered production champion in direct NWL23 self play. Candidate: Rust, depth 2, 12 requested roots x 8 requested trials, E4+S8 budget96, 1200 ms rollout cap, max-score reply, legacy utility, exact endgame threshold 6. Control: registered Rust depth-1 champion, 6 roots x 4 trials, equity pool, same rules/lexicon/guard. Both receive an identical cumulative **15,000 ms game clock per side per game**, measured with a monotonic high-resolution timer around every `choose`. M1060 candidate side search wall ranged 3.36–10.28 s/game (mean 6.27 s); 15 s gives headroom over observed candidate use while imposing the same hard game budget on both arms. No per-game budget tuning after launch.

Frozen timeout rule: after a decision returns, charge its full elapsed wall to the acting side. If elapsed is greater than or equal to its remaining clock, immediately award that game to the other side by clock forfeit; do not apply the returned move. This prospective adjudication applies identically to both arms. Record overrun separately and report all forfeits. Illegal moves, runtime errors, incomplete traces, or integrity failures stop the experiment; no replacements.

## Design and outcomes

Run **20 fresh clusters / 40 games**, each cluster reinitializing both seat-swapped games from the same NWL23 `Game` seed, candidate player 0 then player 1. Planned seed block **20301527-20301546**, subject to successful synthetic-only pilot and freeze. Candidate identity retains the same deterministic search RNG seed across both seats. Use one thread and WESPA double rules.

Primary: candidate W/D score rate (win=1, draw=.5, loss=0), with a two-sided 95% percentile bootstrap interval resampling 20 paired seed clusters, 20,000 replicates, fixed bootstrap RNG seed `10610061`. Report W/D/L and candidate game-point deltas per cluster. Supporting: spread (excluding clock forfeits from completed-score spread mean and separately listing forfeits), per-side charged game clocks, whole-game wall, candidate full/fallback depth-2 trials, cap hits, and per-decision wall. Freeze all criteria and analysis before games; no champion promotion or default change from this local panel.

## Replay/integrity

For each decision, persist the acting player's pre-move legal public view (board, acting rack, public scores, bag count, opponent rack size, combined unseen multiset), chosen action/notation, elapsed/remaining clock, applied/forfeit status, and candidate root/trial telemetry. Never serialize the hidden split of bag and opponent rack. Flush each complete game to JSONL with exact seed/seat, final W/D/spread or forfeit, clocks, and trace. Require exact 40-game coverage, two seats per seed, legal applied actions, all terminal or adjudicated by the frozen clock rule, and at least two activated candidate roots on at least 90% of candidate decisions with >=2 admitted roots. From completed traces, freeze replay selections before value analysis: up to three highest-cost candidate decisions from candidate-loss games (including a final pre-forfeit decision) plus three ordinary controls nearest the median candidate decision wall from non-loss games. Validate replay views contain no hidden split or future state.

Before reservation: run corrected CLI/import checks and synthetic calls only; verify a real native candidate decision visits multiple roots, champion invocation works, clock boundary cases adjudicate as frozen, and public trace serializer excludes hidden state. After pass, freeze source/native/lexicon/settings and register the fresh block. M1060 and M1038 are preserved; no M1038 invocation/change.

# Memory schema

| Kind | Id | Where |
| --- | --- | --- |
| Decision | `D-###` | `DECISION_LOG.md` |
| Hypothesis | `HY-###` | `HYPOTHESES.md` |
| Experiment | `EX-###` | `EXPERIMENT_REGISTRY.md` and `experiments/EX` or `HY` JSON |
| Bug | `B-###` | `BUG_LEDGER.md` |
| Source | `R-###` | `RESEARCH_INDEX.md` |
| Session | date | `session_checkpoints/YYYY-MM-DD.md` and a bullet in `SESSION_LOG.md` |
| Comms | v1 | `COMMS_PROTOCOL.md`; session handoff via `DONE\|...` packets (see protocol) |

A result JSON should carry lexicon name, lexicon size, seed, agents, endgame mode, games, wins, draws, losses, score-rate, standard error, interval, mean spread, and elapsed seconds when the run was timed.

Labels to keep distinct in prose: verified (we ran it), source-reported (the paper or README said it), hypothesis (not yet run or not yet decided), speculation.

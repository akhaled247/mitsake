# Experiment registry

| ID | Hypothesis | Sample | Result | Record |
| --- | --- | --- | --- | --- |
| EX-000 | Timing only | 1 game, seed 2 | 2.42 s, 23 turns. Not a result | `BASELINE_RESULTS.md` |
| EX-001 | HY-001 | 30 games, seed 20261010, ENABLE, alternate start | Inconclusive. Score-rate 0.55, interval 0.372–0.728, spread −3.7 | `experiments/HY-001.json` |
| EX-002 | HY-002 | 20 games, seed 20261011, ENABLE, alternate start | Greedy won 20/20, spread +403 | `experiments/HY-002.json` |
| EX-003 | Search smoke | 1 position, seed 7, 5×4 | 1.938 s, `H8 PIBAL 20`. Not a match | `experiments/search_probe.json` |

Controlled variables in EX-001 and EX-002: same lexicon, same endgame mode, same engine, starting seat alternates, each game has its own seed. The agents differ only in how they rank plays. When no play exists they share the exchange fallback, except `random`, which never reaches that fallback while a play exists.

No experiment has used Quackle, Macondo, BestBot, or CSW24.

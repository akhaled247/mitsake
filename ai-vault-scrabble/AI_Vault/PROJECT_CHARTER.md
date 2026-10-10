# Project charter

Build a local English Scrabble engine aimed at WESPA play and, later, CSW24. The long-term question is whether a carefully measured local engine can match the strongest public engines and, only with match evidence, the strongest humans. That question is open. This repository does not claim that outcome.

Near-term objective: a correct rules engine, diagnostic agents, and a benchmark record that a later session can extend without trusting the chat.

Out of scope until the lexicon and the clock exist: rated human play, a GUI, and any claim about Nigel Richards.

Success levels, and the bar for each:

| Level | Bar | State on 2026-10-10 |
| --- | --- | --- |
| 1 Runnable | The program starts and plays a game | Met |
| 2 Correct | Tests cover tiles, premiums, scoring, completeness on small states, exchanges, endings, save/load, and hidden-rack separation | Met, with the limits in `KNOWN_LIMITATIONS.md` |
| 3 Strategic | A preregistered agent beats the score baseline on a fresh sample | Not met. HY-001 inconclusive |
| 4 Competitive | Repeatable gain against Quackle or Macondo at a stated budget | Not started. Those programs are not built here |
| 5 Research | A controlled result that changes the design | Not met |
| 6 State of the art | Match the strongest public systems | Not met |
| 7 Elite humans | Controlled games against top human play | Not met. No such games were played |

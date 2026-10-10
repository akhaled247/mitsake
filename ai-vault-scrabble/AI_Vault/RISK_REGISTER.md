# Risk register

| Risk | Why it matters | Mitigation |
| --- | --- | --- |
| Reporting ENABLE games as CSW24 strength | The lexicons differ. A leaderboard claim would be false | Every result file stores `lexicon` and `lexicon_size`. Charter forbids the relabel |
| Redistributing CSW24 | Copyright | D-002. The loader can take a path later; the repo must not gain a copy |
| Tuning the heuristic on HY-001 and citing those games | The interval already includes 0.5. Fitting would manufacture a win | D-007. Next sample must be new seeds |
| Search reading `Game.racks[opponent]` | That is cheating, and it would inflate every later result | `PublicView` has no such field. A unit test locks the field set |
| Treating 20/20 as certainty 1.0 | The normal SE is 0 when variance is 0 | Protocol requires a Wilson note in that case. HY-002 records both |
| Porting to Rust before a profile | Install cost, and we might speed up the wrong function | D-001 revisit condition |
| Oracle features leaking into a future model | Suphx-style training can teach the net to expect hidden tiles | Hidden racks stay out of `PublicView`. A future trainer must log them in a side channel |
| Forking Quackle or Macondo and calling it original | Both are GPL, and the charter forbids a wrapped engine | Study the papers and docs. Do not vendor their sources |

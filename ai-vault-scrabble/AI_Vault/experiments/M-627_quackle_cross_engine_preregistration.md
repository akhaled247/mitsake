# M627 preregistration: NWL23 cross-engine strength characterization

**Date:** 2026-11-14. **Status:** selected and preregistered; implementation/feasibility work may proceed. **Primary family:** Data, opponent characterization, or empirical behavioral models. **Family streak:** 1 after M626; this differs from Evaluation / utility.

## Hypothesis and mechanism

The frozen M595 tested Mitsake package, run at the same per-decision wall-clock cap as Quackle's Toronto strategy, will achieve positive average endgame-adjusted spread against that strategy under NWL23 and balanced seats. This tests whether the Macondo-tested package transfers to an independently implemented opponent. It is a strength characterization, not an algorithm treatment and not evidence for the official Macondo ladder.

## Baseline and treatment

- **Mitsake:** exact M595 tested package and its frozen source/model/lexicon lineage; `equity4_score8_budget96` as documented in the M595 implementation freeze. Preserve its registered controls and scoring rules. Use 1,000 ms per decision for this separate cross-engine study; do not call it the unchanged EX-182 court.
- **Quackle:** Toronto/Championship strategy at source commit `35e11bb21a3bf362c533541d0b5fe8ad92a0c08f`, run with one thread and a 1-second per-turn cap. Because upstream exposes an integer-seconds parameter, the target cap is exactly one second. Call it “Toronto strategy, 1-second cap,” not the stock 66-second configuration.
- Both engines use the standard English 100-tile distribution, 15x15 board, NWL23 word membership, exchange rules, and endgame score adjustment. Build Quackle's temporary DAWG/GADDAG only from the repository's NWL23 word list. Never use Quackle's bundled dictionary data for this panel.

## Feasibility gates before the panel

1. Build an external adapter without copying Quackle code or licensed assets into Mitsake. Use Quackle's own game API for its player and a process boundary for Mitsake.
2. Prove exact accepted-word membership parity on every NWL23 word, report count and SHA-256 of input text, and check a frozen sample of accepted/rejected words through Quackle's loaded lexicon.
3. Validate each engine's selected move with the independent game state before commit; require zero illegal moves and complete terminal games in smoke games excluded from the strength seed block.
4. Measure per-decision wall time for both players. Confirm both are bounded to 1,000 ms with no material systematic overrun. If the Quackle timer is only advisory or the Mitsake package cannot use the same clock cap, stop before strength collection and amend this registration before changing the design.
5. Confirm reproducible game initialization for a fixed seed. Pairing is by game seed and seat swap; do not claim common-random-number coupling, since engine searches may consume their own random streams.

## Collection design

- 20 independent game seeds, `20270673` through `20270692` inclusive. Each seed produces two games: one engine in each starting seat, with the same seed reinitialized for each game. This yields 20 seat-balanced pairs / 40 games. Reserve these seeds in `docs/plan/benchmark-seeds.md`; do not use them in adapter smoke tests.
- Use a single thread per engine, sequential games, fresh isolated output paths, and a combined wall cap of 14,400 seconds. No replacement seeds or partial-panel outcome inspection. Capture per-turn logs and the complete final game for each match.
- Analyze only after all 40 games and input hashes pass. Pair outcome is the average of Mitsake-oriented endgame-adjusted spread across the two seat-swapped games for that seed. Primary estimate: mean of the 20 pair outcomes with a two-sided 95% paired t interval. Also report game W/D/L, score rate, raw per-seat spread, actual decision-time distributions, illegal actions, and all terminal/integrity checks.

## Decision rules and falsification

- Evidence supporting the registered directional hypothesis requires the paired 95% interval's lower endpoint above zero and all feasibility/integrity gates passing.
- The hypothesis is contradicted for this opponent/configuration if the paired 95% interval's upper endpoint is below zero.
- Any interval containing zero is inconclusive; do not use W/D/L alone, inspect repeatedly, or tune on these games.
- A positive result supports only the tested M595 package against this one Quackle strategy at a 1-second cap. A negative result is evidence of an opponent-specific or general transfer gap to diagnose. Neither outcome changes the active champion, default, Macondo court, or promotion thresholds.

## Contamination, scope, and provenance

The study does not train on M626 or any held-out M621 outcomes. M621 held-out actions/oracle results stay sealed. M595 is the rung-13-cleared tested package, while champion/default adoption remains pending; report it as a tested candidate package, not as the active champion. The only lexicon is the repository's attributed NWL23 text. Quackle remains an external standalone opponent under GPL-3.0-or-later; do not copy its implementation or bundled DAWG/GADDAG, leave tables, or strategy files into Mitsake.

## Stop conditions and artifacts

Stop before strength collection if any feasibility gate fails. Archive the adapter source, Quackle patch (if any), build logs, generated external dictionary hashes/counts, engine hashes/configs, seed mapping, raw game files, turn-level time/legality logs, analyzer, results, and decision. Keep all generated dictionary/game data under the designated experiment artifacts or temporary external build area; do not change production defaults or official benchmark definitions.

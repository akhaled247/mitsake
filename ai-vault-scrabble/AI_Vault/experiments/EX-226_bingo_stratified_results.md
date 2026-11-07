# EX-226 results: bingo-stratified hidden-rack worlds

## Disposition

**Crushed screen; rung 13 remains blocked. No confirm was run.** The registered screen mean was **−53.0** (95% CI **−92.45..−13.55**), score rate **0.00**, 0–5. Both preregistered crush conditions were met (mean ≤−40 and score rate ≤.15). The hasty-cgp diagnostic guardrail was non-collapsing: **+11.0** (95% CI **−38.62..+60.62**), score rate **.40**, 2–3.

## Registration and court

- Screen seeds: `20264031–20264035`; guardrail seeds: `20264051–20264055`. Registered before implementation; no confirm block was consumed.
- Panel JSONs: `bench-external/EX-226_scrun_20264031_5games.json` and `bench-external/EX-226_guardrail_20264051_5games.json`.
- Code was dirty on HEAD `24f491e`; the JSON revision names HEAD and does not contain the uncommitted implementation.
- Court: Rust depth 2; 1200 ms cap; 12 candidates; 8 trials; `equity_score_union`; legal-state transitions; bingo-stratified rack sampling; max-score reply; spread objective; exact endgame threshold 6; score-sacrifice guard on; opponent model uniform.
- Exact panel commands used `scripts/ex043_macondo_panel.py`, `--macondo-opponent macondo-simming` (screen) / `macondo-hasty-cgp` (guardrail), the registered seeds and game counts, and explicit `--search-depth2-transition legal_state --search-depth2-rack-sampling bingo_stratified` flags.

## Diagnostics

Screen diagnostics: 62 search decisions, 32 cap hits (**.5161** cap-hit fraction), 7,098 full depth-2 trials, 1,534 fallback trials, mean search time **1,140.192 ms/decision**. Exact endgame solved once (44 nodes, .018 seconds). Posterior diagnostics were zero. Guardrail diagnostics: 62 decisions, 33 cap hits (**.5323**), 5,429 full trials, 2,283 fallback trials, mean **1,275.086 ms/decision**; 8 exact solves / 49,574 nodes / 1.573 seconds. Posterior diagnostics were zero.

All 5 screen and 5 guardrail games have complete timelines and terminal records. Court overrides in each trace contain the EX-226 parameters. Guardrail replay final spreads exactly match its panel. The five simming replays diverged from panel results, consistent with the known time-dependent Macondo simming nondeterminism; panel outcomes remain authoritative. Panel vs replay spread by screen seed: `20264031 −42 / +111`, `20264032 −8 / −49`, `20264033 −16 / +131`, `20264034 −88 / −285`, `20264035 −111 / −194`.

## Replay loss patterns

- Every panel game was a loss; the simming panel score rate was 0.00.
- Several replay games show large opponent scores despite the rack-capability stratification: `JAEGERS` 90, `STAUMREL` 61, `ENDPOINT` 176, `AGONIZE` 95, and `VULCANIC` 90.
- Seed `20264034` replay had multiple large moves (`ENDPOINT` 176, `SNIFfLY` 89, `PEASCOD` 78); it ended at replay spread −285.
- Seed `20264035` replay showed `AGONIZE` 95 and `VULCANIC` 90; it ended at replay spread −194.
- Replay divergences prevent treating any particular move sequence as the panel’s causal explanation. The aggregate panel result and cap-hit diagnostics are the evidence for this disposition.

## Gates and provenance

- Pre-change pytest: 434 passed, 1 skipped (386.24s).
- Final release maturin build succeeded; Rust library tests: 10 passed.
- Post-change pytest: 434 passed, 1 skipped (385.44s).
- Survey sources: González Romero et al., [*Heuristics and Fishing in Scrabble*](https://www.lirmm.fr/ecai2012/images/stories/ecai_doc/pdf/workshop/W33_ComputerGames.pdf); Sheppard, [*World-championship-caliber Scrabble*](https://ijcai.org/proceedings/2007/239). The implementation derives rack classes from the loaded trie and copies no source code or tile data tables.

Next: change the hypothesis before another strength panel; do not reuse any EX-226 seeds.

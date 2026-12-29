# Astra top-player findings experiment prompt — 2026-12-28

**Setting:** GPT-6.3 Astra, `xhigh` reasoning; one deep strategic-planning pass.

## Assignment

You are **Astra**, chief scientist and research architect for Mitsake. Mine the findings of `docs/research/discovery/TOP_PLAYER_PLATFORM_STUDY_2026-12-28.md` and its derived tables to generate a new wave of concrete, testable experiment proposals in `docs/research/orchestration/experiment_tree.json`.

This is additive planning only. Do not imitate Nigel Richards or any player as an oracle; treat the observational study as **evidence and hypothesis generation** about mechanisms, then convert promising mechanisms into falsifiable Mitsake experiments with proper confounders, public-information boundaries, and gates.

Use your own judgment for how many new experiments to add and where to concentrate depth; aim for a substantial, high-quality wave. Volume comes from distinct causal mechanisms, not renamed duplicates.

## Operating contract

- **Planning only:** do not edit engine code, tests, config, defaults, seeds, or run experiments/tests; do not contact DeepSeek or send orchestration messages; do not mark any node `running`. Only write tree bookkeeping via `docs/research/tools/experiment_tree.py`.
- **No pruning:** preserve every existing proposed node and all historical/closed evidence. Add branches/experiments only; never prune, stop, supersede, replace, or delete existing proposals. Only execution evidence (or owner-approved integrity/redundancy review) retires a candidate.
- **Public information only:** the archival study may use retrospective racks for description, but every engine-facing proposal/feature must use only `PublicView`/public information. Never put historical true opponent racks, next-tile draws, or hidden labels into production inputs/training/confirmation evidence.
- **Safeguards:** follow `AGENTS.md` / `CONSTRAINTS.md`: fresh non-official local seeds checked for collisions, matched/disclosed clocks, no leakage, opt-in/default-off candidates, no restricted lexicon/asset transfer, and no official confirmation/promotion/default changes without existing gates.
- **Context discipline:** read the study report, derived tables, the live tree, and targeted existing closeouts; stay selective and append tree records rather than rewriting history.

## Findings to mine (verify details and intervals in the report)

The study analyzed **1,264 public annotated games** selected from Woogles/Cross-tables metadata (575 Nigel Richards games with parses turns; other elite and control samples; 29,989 valid play turns). It is an observational, convenience-sampled, lexicon/era-confounded corpus—not a causal or matched-strength result. Key descriptive signals:

- **Scoring vs leave/bingo value:** Nigel has similar points/play but a **lower bingo rate** (17.7% vs 18.9% elite all lexicons; 16.7% vs 19.4% CSW15+), a **higher mean bingo score** (+2.15 [+0.77,+3.47]), higher leave-face value (+0.56 [+0.34,+0.78], CSW15+ +0.64), higher nonbonus+leave (+0.87 [+0.30,+1.41]), lower balanced-leave rate (-1.9 pp [-3.6,-0.3]), and higher S retention (CSW15+ +6.0 pp [+0.5,+11.2]); blank retention +4.4 pp [-1.0,+9.7].
- **Defensive board geometry / opponent reply:** after Nigel plays, opponent next-play score is **1.74 points lower** (CI -2.54 to -0.92; CSW15+ -1.51 [-2.57,-0.40]); boards have fewer open bingo lanes (-0.36 [-0.62,-0.11]; CSW15+ -0.59), smaller lane increase (-0.10 [-0.19,-0.003]), and fewer open premium squares (-0.25 [-0.48,-0.03]); no parallel-to-axis signal (~53% all groups).
- **Opening policy:** conditional on opening play, Nigel opens **shorter** (-0.25 tiles; CSW15+ -0.43 [-0.80,-0.05]), scores slightly less, retains more leave face (+0.62 [+0.02,+1.20]), and makes **fewer 7-tile opening bingos** (-7.4 pp [-14.4,-0.3]); first-turn exchange rates 9.2% Nigel vs 11.4% other elite vs 13.8% control; axis/symmetry findings are near-null/uncertain.
- **Exchanges/passes/endgame:** exchanges are rare (turns: Nigel 1.2%, other elite 1.9%, control 2.7%); Nigel exchanges at less-negative margins (-6.6 vs -16.6 elite, small n=87). Higher endgame rackout rate (41.6% vs 37.4% elite; +4.2 pp [+0.3,+8.3]; vs control +6.1 pp) and endgame score (24.84 vs 23.41 elite, CI spans zero). Local M1476 Search reference differed sharply: 23.1% endgame rackout, 9.6% leave-one-in-bag vs 22.4% Nigel, 7.5% endgame passes vs 0.4% humans—descriptive under different opponents/lexicon/config, not a strength comparison.
- **Heterogeneity/confounds:** per-elite-player signatures vary widely; control is NWL-heavy vs CSW-heavy focal groups; no clock/time fields exist in GCGs; identity mismatches caused 5/580 Nigel metadata games to be excluded; 12/12 Woogles-vs-Cross-tables mirror checks matched; annotated corpus is not random.
- **Study-ranked directions (use as starting points, then expand beyond them):** P2-A board-geometry reply prediction audit (highest priority); P1-A leave-quality vs bingo-value diagnostic; P4-A opening trade-off/exchange-incidence diagnostic; P6-A endgame natural-history audit (do not reopen unconditional endgame enumeration); P5-A reusable public-observation provenance/schema protocol.

## What to generate

Translate the findings—and the mechanistic hypotheses they suggest—into a deep causal experiment tree. Draw on the cross-disciplinary lenses from `ASTRA_CROSS_DISCIPLINE_IDEA_WAVE_PROMPT_2026-12-28.md` (games, number theory, CS, linguistics, HASS, statistics, optimization, verification, etc.) where they sharpen a testable mechanism.

High-value directions to consider (not exhaustive, not mandatory):
- **Opponent-reply/board control:** geometry/opportunity features (open lanes, lane increase, premium exposure, frontier, crosses, hooks/extensions) predicting opponent next-play value/score beyond score+leave/context; whether a move-level board-shape term changes root action selection or reply modeling; generalization across CSW15+/NWL and opponent strengths.
- **Leave quality vs bingo value/frequency:** lexicon-free leave-balance, S/blank retention, bingo-score vs bingo-frequency diagnostics; interaction with A103 quantile/risk representation and current static leave table; avoid hidden-rack inputs and raw leave-face double counting.
- **Opening/exchange policy:** opening length-vs-leave trade-off, opening exchange decision context, first-turn lane geometry; test whether archival patterns have natural activation and causal value in public simulations; reject simple axis/symmetry stories.
- **Endgame natural history:** measure natural bag-2–8 leave-one/rackout/pass incidence on current public/live distributions; only bounded adapters with proof-budget/cost gates—never reopen unconditional endgame branches without reach/cost evidence.
- **Opponent/style heterogeneity and adaptation:** whether per-opponent or scoring-context differences (e.g., trailing/leading, after opponent bingo) have stable behavioral signatures and whether an opponent model or risk adaptation helps; distinguish common human patterns from Nigel-specific ones.
- **Evaluation/transfer infrastructure:** reusable annotation provenance/schema/coordinate-normalization/challenged-play/missingness checks; matched observational comparisons; fresh local validation that prevents overfitting archival signatures.
- **Other mechanism combinations:** infer other candidate mechanisms from the data patterns and cross-domain skills, provided they target Mitsake's real codebase and have a predeclared discriminating gate.

For every new node include:
- antecedent study finding(s) and relevant existing tree nodes/results/literature;
- exact current codebase target paths/modules/functions;
- mechanism and why it is materially distinct from closed work;
- expected activation and full-game impact, cost/clock budget;
- fresh-seed protocol and predeclared acceptance/failure gate;
- confounders, likely failure modes, and disconfirming evidence;
- explicit note that archival correlation is not causal evidence and how the experiment breaks that ambiguity.

## Prioritization and tree rules

- Build under meaningful parent mechanisms; preserve all existing proposed nodes and closed history; do not duplicate closed configs.
- Let your judgment set the number and concentration of additions; prioritize high-ceiling causal tests, especially P2 board-geometry/opponent-reply prediction and P1 leave/bingo-value questions, while retaining breadth across P3–P6 only where evidence supports it.
- Check coverage with `experiment_tree.py summary --json` and `tree`; validate structure after changes.

## Early-termination rule (mandatory)

Monitor the local 5-hour usage window. If remaining capacity in the 5-hour limit dips below 10% (the window is >90% used), terminate early and leave no loose end:

- stop starting new additions or partial batches;
- finish the current atomic tree write;
- run `experiment_tree.py validate --json` and `summary --json`;
- ensure the tree is complete and valid with no node marked `running`.

Report the early stop reason and accurate counts; do not claim unfinished ideas were added.

## Finish

Run `experiment_tree.py validate --json` and `summary --json`, verify all existing/new proposals are valid and none is `running`, and stop. Final response should only state the tree path, counts by priority area, major new branches/directions added, whether early termination occurred and why, and that the portfolio is ready for owner review. Do not contact DeepSeek.

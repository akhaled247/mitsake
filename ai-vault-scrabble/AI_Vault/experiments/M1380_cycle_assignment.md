# M1380 cycle assignment

M1379 ruled out the frozen afterstate teacher's required +0.05 MP/root gain: 754/1,344 choices changed, with 99 loss→win and 97 win→loss reversals, for +0.000744 MP/root and 95% CI [-0.01972,+0.02158]. That balanced set of direct terminal pair labels makes a new mechanism testable: learn a compact pairwise gate that predicts when to accept the teacher's alternate move over the static chooser. This is a new policy layer trained on M1379 and evaluated only on fresh roots/worlds; it does not reuse the exposed M1297 labels.

OpenCode proposed loss-rooted exact endgame work. I reject that route as duplicate: M1291 explicitly closed bag-empty exact dispatch after 0/7 W/D/L category misses. M1380 keeps the decision domain midgame and tests the direct pairwise outcome gate instead.

Artificial Analysis v5.1.1 remains DeepSeek V4.1 Flash 1214 Max/High 40/37 versus GPT-6 Luna Max/xhigh/high/medium/non-reasoning/low 24/21/19/16/9/9 (refreshed 2026-12-24). The configured DeepSeek free alias is available; exact release mapping uncertain, so retain OpenCode-manager/Luna-implementer assignment. Source: https://artificialanalysis.ai/models/comparisons/deepseek-v4-1-flash-vs-gpt-6-luna.

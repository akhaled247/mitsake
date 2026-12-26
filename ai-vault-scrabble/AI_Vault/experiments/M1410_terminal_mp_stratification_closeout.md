# M1410 closeout — proxy stratification did not reduce terminal MP error

**Verdict: no advance.** On 24 fresh local public roots, 15 had different current 6x4 and static score-rank-one actions. Sixteen paired physical worlds were evaluated per changed root, with 12/15 finite-pool mean MP differences nonzero. Using six expensive worlds per estimate, proxy-stratified sampling had RMSE **0.14668** versus **0.14574** for uniform sampling (−0.65% relative reduction, a small regression). The root-cluster bootstrap 95% interval for uniform-minus-stratified RMSE was **[−0.00575, +0.00483]**. The registered 25% reduction gate failed.

The runner's final summary mistakenly summed an empty comprehension for proxy CPU time and reported zero. An independent calculation from its 15 preserved progress rows gives proxy CPU **0.26771 s/root** and six-world terminal CPU **0.48398 s/root**, a **55.3%** ratio; the 25% cost gate also fails. The independent correction is `M1410_summary_audit.json`. This audit used only saved aggregates and did not rerun worlds. All 480 terminal continuations passed replay checks. Process wall time was 24.04 s. No production code/default changed.

Fresh root seeds: 14101001–14101024. Evidence: `M1410_results.json`, `M1410_progress.jsonl`, `M1410_source_freeze.json`, summary audit, and runner `mitsake/scripts/m1410_terminal_mp_stratification.py`.

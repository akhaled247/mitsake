# M1143 explicit native prewarm closeout

**Verdict: prewarm removes initialization from decision wall; total wall is nearly unchanged at fixed work.** Eight paired cold/prewarm calls on the frozen historical-slow positions all returned legal moves, matched exactly, and completed all 24 full trials. Source/native identity was held fixed.

Median cold decision wall was **1,550 ms**. Explicit `_ensure_trie` prewarm took **1,303 ms**, and the decision then took **204 ms**. Median decision-wall reduction was **1,347 ms**. Median cold decision CPU was 1,523 ms; prewarm decision CPU was 211 ms. Median prewarm-plus-decision total wall was **1,516 ms**, only **47 ms** below cold decision wall.

This is a clock-boundary improvement, not reduced total work: initialization moves earlier. It can protect first-move clock from trie/KLV setup, but any integration must report startup separately and benchmark clock rules must define whether startup is excluded. All actions stayed identical, so this does not show a playing-strength gain at the fixed 24-trial budget.

No production source/default/seed change. Next development question: use the now-available per-decision budget for more depth-2 samples and check heldout decision utility; any strength claim still requires a fresh serious-opponent panel with actual game-total thinking-time accounting.

Artifacts: `M1143_explicit_native_prewarm_preregistration.md`, `M1143_explicit_native_prewarm.py`, `M1143_frozen_fixtures.json`, `M1143_progress.jsonl`, and `M1143_results.json`.

# M703 preregistration amendment 01: rank aggregation source note

**Recorded before M703 implementation or seed use (2026-11-17).** The fixed pooled selector uses normalized average-tie ranks. Dwork, Kumar, Naor, and Sivakumar, “Rank Aggregation Methods for the Web” (WWW 2001), formulate combining rankings from multiple sources and compare methods including Borda; the paper's Web search sources and objectives differ from Scrabble root actions. Transfer mechanism: combine independent rank signals without assuming their raw scores are calibrated to the same scale. M703 fixes a 0.25 context-rank contribution before data; it does not claim that Borda or rank averaging is optimal for regret. Primary source: https://www.wisdom.weizmann.ac.il/~naor/PAPERS/rank_www10.html . No code copied.

No hypothesis, source-frame, coefficient, metric, or threshold changes. This note is added before implementation and collection.

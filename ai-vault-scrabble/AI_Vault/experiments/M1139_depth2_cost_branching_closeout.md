# M1139 depth-2 branching and decision wall closeout

**Verdict: legal root count does not explain the costly tail.** The complete cohort contained 482 Mitsake legal-play decisions from 40 M1126 depth-2 game0 traces; five exchange/pass decisions were separately recorded. All start/completion pairs aligned, all public inventories reconciled, and all recorded plays were regenerated as legal.

Spearman correlation between log legal-play count and log historical decision wall was **0.278**, with a 40-cluster bootstrap 95% interval **[0.175, 0.392]**. The top wall decile had median **254.5** legal roots versus **341** in the remainder (ratio **0.746**), so the preregistered branching-led-tail gate failed. Phase medians were early 278 ms, middle 230 ms, late 213 ms, and bag below seven 52 ms.

The top wall decile was almost entirely near the **2,000 ms** cooperative cap; its median was 1,786 ms versus 193 ms for the remainder. This right-censoring makes historical wall a weak measure of unconstrained computation. Root count is not the cost driver. Next profile current SearchAgent stage/trial telemetry on frozen high-wall and ordinary public views; record the current source/native identity and avoid claiming direct performance equivalence with M1126.

Artifacts: `M1139_depth2_cost_branching_preregistration.md`, `M1139_depth2_cost_branching.py`, `M1139_decisions.jsonl`, and `M1139_results.json`.

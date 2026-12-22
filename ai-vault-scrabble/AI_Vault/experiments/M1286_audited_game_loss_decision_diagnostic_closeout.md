# M1286 closeout: decision proxies in audited Macondo games

**Disposition: NO GENERAL LOSS-ASSOCIATED D1 ERROR SIGNAL; ONE LATE ROOT-OMISSION CASE TO FOLLOW UP.** On 12 unique M1284 control-arm clusters, balanced by phase and game W/L, loss-minus-win actual chosen-root regret against the 32-world depth2 legacy reference was +0.81 points (95% stratified cluster-bootstrap CI [-4.15,+5.58]). The same difference for the full-32 depth1 best root was +2.42 [-0.93,+5.68]. Four-world depth1 sampling regret was -0.22 [-0.61,+0.17]. These intervals do not support a general association between these proxy errors and actual losses.

The depth2 union-best root was outside equity-six on **1/12** views: a late-game loss at bag count 9, where the union proxy's candidate led the equity-six proxy best by 15.03 points. The same candidate had mean depth1 value -29.85 and depth2 value +17.39; the recorded move's depth2-reference regret was 15.03. All other sampled views had no omission. Loss-minus-win omission delta was +2.51 [0.00,+5.01], driven by that single case. This is a specific phase-limited clue, not evidence that wider admission improves game results.

The outcome-stratified 12-view diagnostic used only public views, legal generated roots, the recorded chosen action, and audited final W/L labels. Hidden racks and actual draws were excluded. An independent audit verified all hashes, matrices, cluster balance, 768 sampling replicates, and every bootstrap interval. There is no causal counterfactual: depth2 legacy is a shallow proxy, and the cohort is small and exposed.

**Next:** test whether late-game outside-equity-six depth2 candidates recur on additional disjoint M1284 clusters before considering a late-only candidate-admission prototype. Do not infer strength from M1284 positions.

Artifacts: `M1286_audited_game_loss_decision_diagnostic_preregistration.md`, result `M1286_audited_game_loss_decision_diagnostic.json`, independent audit `M1286_audited_game_loss_decision_diagnostic_audit.json`, and runners `mitsake/scripts/m1286_audited_game_loss_decision_diagnostic.py` / `m1286_audited_game_loss_decision_diagnostic_audit.py`.

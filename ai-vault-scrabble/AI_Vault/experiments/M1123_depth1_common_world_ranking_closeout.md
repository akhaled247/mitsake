# M1123 depth-one common-world root ranking — closeout

**Disposition: stop before full-game holdout; no production integration retained.**

The preregistered seedless screen compared independent opponent-rack sampling with a common hidden rack/draw order across the same six native-ranked roots. Eight M1099 public views were selected from clusters not used by M1103/M1106: four historical loss clusters and four clusters with a win. The action freeze completed before any holdout worlds were generated. Every arm completed 24 trials (six roots × four trials), all returned actions were legal and within the frozen root list, and root counts were six in all views. The selected action differed on 4/8 views.

The preregistered early cost gate failed: geometric mean treatment/control search wall ratio **1.3134** (maximum **3.3574**), above the required **1.20**. Per the registered sequential gate, the 64-world-per-view full-game holdout was not run. There is no decision-quality, win/draw, spread, or strength result.

Implementation used the existing generic `search_choose_depth2` native machinery with `rollout_depth=1`. Although legal and complete, its overhead is too high for this route. The Python dispatch and eligibility changes were scoped-reverted; champion defaults and the prior native path remain unchanged. The added focused smoke test passed with the repo venv before the revert (8 focused tests passed across M1123, native eligibility, and M151). The first test invocation used machine-wide Python and failed on a stale external wheel; it is not the passing validation. The action-freeze script initially exited after writing the valid freeze because its final `print` passed `flush` to `json.dumps`; the output call was corrected, and the frozen file was not rerun or overwritten.

Artifacts: preregistration and its pre-measurement cohort amendment, `M1123_frozen_actions.json`, and `mitsake/scripts/m1123_depth1_common_world_ranking.py`. The failed initial cohort feasibility check produced no actions or outcomes. No match seeds were reserved or used.

# Session checkpoint: M665-M667

**Date:** 2026-11-16  
**Loop:** `NWL23-MACONDO-ELITE`, still ACTIVE. No production default, champion, EX-182, or ladder status changed. No commit/push. Repository already contained extensive unrelated dirty/untracked work; preserve it.

## Verified state

- **M665:** fresh state collection/replay/root audit passed (400 development / 600 held-out games; 173 / 251 primary groups). The independent Python exact oracle did not complete one development root. No valid regret or strategic evidence. Held-out action/oracle values remain unopened. All M665 seeds are retired. See `experiments/M-665_disposition.md`; do not rerun the same oracle or open held-out values.
- **M666:** preregistered paired threshold 8-vs-6 panel was run once with hash-verified source/runtime under its 7,200s cap. Control completed 40/40 seat-swapped games in about 103 minutes; treatment was stopped after about 14 minutes when the combined cap expired. No comparison/outcome analysis was done. Seeds 20296028-20296047 are retired. See `experiments/M-666_disposition.md`, `M-666_execution.json`, and complete/partial panel artifacts. Do not inspect control results, resume treatment, replace, pool, or analyze. No strength inference.
- **M667:** required three-family slate selected Data/opponent characterization after Search-family streak 2. Preregistered a finite online Bayesian mixture over fixed leave coefficients `{0.75, 1.0, 1.25, 1.5, 2.0}` vs fixed gamma 1.25, prequential NLL, 40 development / 40 held-out games, minimum 30 held-out groups / 250 choices, +0.01 nats/action and 95% game-bootstrap lower bound >0. See `experiments/M-666_post_disposition_three_family_slate.md` and `M-667_online_bayesian_action_model_preregistration.md`.
- Implemented the isolated pure scorer in `mitsake/scrabble_engine/bayesian_action_mixture.py`. It is not connected to engine decisions. Focused command `cd mitsake; .\.venv\Scripts\python.exe -m pytest tests/test_bayesian_action_mixture.py tests/test_m666_analyze.py --tb=line --override-ini addopts= -q` passed **8 tests**. M641/M640 support/runtime projections are feasibility evidence only: M641 80 games/16 plies in 1,437.28s, 587 eligible actions / 80 groups; projected M667 held-out support about 293 actions. No M667 seed reserved or data collected.

## Exact continuation point

1. Inspect/freeze M640 replay and scoring dependencies; verify `acting_rack_before` means pre-choice rack and no Mitsake rack leaks.
2. Add an end-to-end synthetic prequential fixture proving each game resets the prior and each action is scored before its update.
3. Freeze M667 collector, scorer, split, source/runtime hashes, and watchdog. Reserve seeds **20296048-20296127** only after that freeze; split indices 0-39 development, 40-79 held-out.
4. Collect once under the preregistered 3,600s cap. Freeze raw inputs before scoring; preserve held-out action/rack labels until all hashes and development checks pass.
5. Score once with the preregistered filter (legal Macondo plays where `bag_count_before >= 10`), report full-game-cluster uncertainty, and make only a predictive claim. Any predictive pass requires a separate downstream decision-value/strength experiment.

Do not modify `docs/plan/benchmark-seeds.md` retroactively: it is an input hashed into the frozen M666 experiment. It currently records the next unreserved seed as **20296048**. Record M667's reservation prospectively when its source freeze is ready.

No processes from M666 are running. M667 prototype has no raw game inputs, outcome data, or parameter fits.

## Session handoff packet

`DONE|M665-M667-checkpoint|result=M665 oracle infeasible; M666 paired panel infeasible at cap; M667 prototype verified and selected|decision=no strength inference; defaults unchanged|tests=8 focused passed|experiment=M666 seed block retired; M667 data not collected|artifacts=experiments/M-665_disposition.md,experiments/M-666_disposition.md,experiments/M-667_prototype_and_feasibility.md|next=audit M640 source/rack timing then freeze M667 data pipeline|src=tasks/todo.md#M667`

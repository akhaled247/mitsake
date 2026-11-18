# 2026-11-16 checkpoint: M672 disposed; M673 preregistered

## Current authority/state

- Champion remains `champion-guarded-legacy-depth1`; no production default, champion, or formal EX-182 change. Workspace has extensive pre-existing user work; no reset/clean/commit/push.
- M671 failed before gameplay from unsupported CLI option. No panel data; seeds 20296128-20296152 retired.
- M672 screen and independent confirmation passed integrity. Confirmation mean -1.4, paired t95 df19 CI [-76.034,+73.234]; adoption gate failed, upper CI positive, classify inconclusive. Screen mean +57.8 was futility-only and not pooled. All M672 seeds 20296153-20296177 retired; next external seed 20296178. No strength-superiority claim. Details: `experiments/M-672_disposition.md`.
- Family streak: Root candidate generation/action support = 1. New slate selected M673 Opponent action/reply policy, streak 1.

## M673 active hypothesis

Preregistration: `experiments/M-673_ambiguity_aware_reply_preregistration.md`; three-family slate/source notes: `experiments/M-673_post_M672_three_family_slate.md`. Hypothesis: select root move by minimizing worst-case regret across frozen `max_score`, `max_equity`, and `level5_mix` reply models. Equal selection budget is 1,152 model-world calls/root for a fixed equity top-12 action support; evaluate selected choices with an independent 256-common-world reference. Diagnostic only; a pass permits a separately registered strength panel, not promotion. No data or seeds collected.

Tier-1 pure algorithm implementation: `mitsake/scrabble_engine/robust_reply_policy.py`; tests: `mitsake/tests/test_robust_reply_policy.py`. Focused test command from `mitsake`: `.venv/Scripts/python.exe -m pytest -q -o addopts= tests/test_robust_reply_policy.py` -> **3 passed**. It verifies an exact compromise matrix, tie order, and validation failures. This does not verify the engine adapter or empirical mechanism.

External source notes in slate: Shen & How 2019 adversarial opponent ensemble (arXiv:1909.08735), Ganzfried et al. 2022 opponent modeling (arXiv:2212.06027), and Consistent Opponent Modeling 2025 (arXiv:2508.17671). Only ensemble diversity/robustness is transferred as an idea; no external code copied. The 2025 finite sequence-form optimization is not assumed scalable to Scrabble.

## Exact next action

From `C:\GitHub\scrabble\mitsake`, inspect `scrabble_engine/agents.py` and `scrabble_native/src/search.rs` around depth-2 candidate utility and reply evaluation. Determine whether all three reply models can be evaluated on identical legal root actions and the same sampled rack worlds without changing production behavior. Build a bounded runtime-only prototype on synthetic/small fixtures; do not generate Macondo positions or reserve seeds until the registered action support, call counter, reference oracle, split, and <=3h evaluation cap are demonstrated. If actual engine semantics cannot be matched exactly, revise the preregistration before any data or close M673 as infeasible.

M670 and earlier frozen cohorts remain closed. No M672 rerun/tuning, no M673 strength inference, no default/champion changes.

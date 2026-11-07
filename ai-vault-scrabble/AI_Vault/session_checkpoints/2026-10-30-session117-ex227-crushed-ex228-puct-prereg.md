# Session 117 checkpoint: EX-227 disposition and EX-228 preregistration

Rung 13 remains blocked. HEAD is `24f491e`; the worktree is dirty and no commits were made.

## Closed slice: M-235 / EX-227

- Simming screen `20264056–20264060`: **mean −45.0**, 95% CI **−111.14..+21.14**, score rate .20, 1–4. Crushed by mean threshold; no confirm.
- Hasty-cgp guardrail `20264076–20264080`: **mean +18.0**, 95% CI **−13.96..+49.96**, score rate .80, 4–1.
- All ten screen/guardrail timelines are complete and terminal; court overrides include `branch_complexity`. Panel/replay screen diverged on all five; guardrail matched 3/5. See `experiments/EX-227_timeline_audit.json`.
- Screen effective-cap distribution saturated at 1,800 ms (min/median/p90/max); cap-hit fraction .0702, mean search 984.143 ms/decision. Results in `experiments/EX-227_branch_complexity_clock_results.md`.
- Pre/post pytest: 434/435 passed, 1 skipped. Focused tests 33 passed, Rust tests 11 passed; release maturin succeeded.

## Active slice: M-236 / EX-228

- Go search survey: `experiments/M-236_go_puct_root_allocation_survey.md`.
- Preregistration: `experiments/EX-228_root_puct_allocation_preregistration.md`.
- Seeds reserved before prereg/code: screen `20264081–20264085`, confirm `20264081–20264100` if eligible, guardrail `20264101–20264105`.
- Pre-change full pytest is pending; start from `mitsake` using `ai-vault-scrabble/.venv`, then implement only the frozen root PUCT allocation policy.

Do not run a Macondo panel concurrently with pytest. Do not reuse EX-227 seeds or commit.

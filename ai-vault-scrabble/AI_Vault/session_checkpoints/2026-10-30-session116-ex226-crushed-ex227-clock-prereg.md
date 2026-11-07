# Session 116 checkpoint: EX-226 disposition and EX-227 preregistration

Rung 13 remains blocked. The tree is dirty at HEAD `24f491e`; no commits were made.

## Closed slice: M-234 / EX-226

- Screen seeds `20264031–20264035`: **mean −53.0**, 95% CI **−92.45..−13.55**, score rate **0.00**, 0–5. Crushed; no confirm.
- Hasty guardrail seeds `20264051–20264055`: **mean +11.0**, 95% CI **−38.62..+60.62**, score rate .40, 2–3.
- Screen and guardrail timelines are complete and terminal for all seeds. Guardrail replays match panel results. Macondo simming replay diverged on all five screen seeds; details in `experiments/EX-226_timeline_audit.json`.
- Results memo: `experiments/EX-226_bingo_stratified_results.md`.
- Final pytest: 434 passed, 1 skipped (385.44s); Rust library tests 10 passed; release maturin succeeded.

## Active slice: M-235 / EX-227

- Chess clock-allocation survey: `experiments/M-235_chess_clock_allocation_survey.md`.
- Preregistration: `experiments/EX-227_branch_complexity_clock_preregistration.md`.
- Seeds reserved before preregistration/code: screen `20264056–20264060`, confirm `20264056–20264075` only if eligible, guardrail `20264076–20264080`.
- Pre-change full pytest is running in unified exec session `50945` from `mitsake`.
- Next: poll session 50945. On pass, implement only `search_clock_policy=branch_complexity` using the frozen formula; release maturin; post-change full pytest; then panel and replay sequentially.

Do not run a Macondo panel while the full pytest gate runs. Continue to use the `ai-vault-scrabble/.venv` venv and no commits.

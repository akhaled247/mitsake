# EX-227 results: branch-complexity clock allocation

## Disposition

**Crushed screen; rung 13 remains blocked. No confirm was run.** The registered screen mean was **−45.0** (95% CI **−111.14..+21.14**), score rate **.20**, 1–4. Mean spread met the preregistered crush condition (≤−40). The hasty-cgp guardrail was non-collapsing: **+18.0** (95% CI **−13.96..+49.96**), score rate **.80**, 4–1.

## Registration and court

- Screen seeds: `20264056–20264060`; guardrail seeds: `20264076–20264080`. The eligible confirm block `20264056–20264075` was not run.
- JSONs: `bench-external/EX-227_scrun_20264056_5games.json` and `bench-external/EX-227_guardrail_20264076_5games.json`.
- JSON revision is HEAD `24f491e`; the worktree was dirty, so the hash does not include the implementation.
- Court: Rust depth 2; base cap 1,200 ms; candidates 12; trials 8; `equity_score_union`; uniform opponent rack; legacy transitions; spread objective; max-score reply; exact endgame threshold 6; score-sacrifice guard on; `search_clock_policy=branch_complexity`.
- Exact panel CLI added `--search-clock-policy branch_complexity`; all other flags matched the EX-182 lead court.

## Diagnostics

Screen: 57 search decisions; cap-hit fraction **.0702**; mean search time **984.143 ms/decision**; 7,421 full trials and 179 fallback trials; 3 exact endgame solves (52,081 nodes, 2.387 seconds). The 54 non-exact decisions all received an effective cap of **1,800 ms** (min/median/p90/max all 1,800), so the preregistered formula saturated at its upper bound throughout the screen. Guardrail: 59 decisions; cap-hit fraction **.0847**; mean **894.756 ms/decision**; 7,737 full and 151 fallback trials; 2 exact solves / 414 nodes / .042 seconds. Effective cap min **1,711.434**, median/p90/max **1,800 ms**. Posterior diagnostics were zero.

Both timeline sets contain all five registered seeds, terminal states, and the correct `branch_complexity` override. Panel/replay results diverged on the simming screen, consistent with time-dependent Macondo simming nondeterminism; the panel is authoritative. Three of five hasty guardrail replay spreads matched exactly; seeds `20264077` and `20264080` diverged by 18 and 28 points. Audit: `EX-227_timeline_audit.json`.

## Replay patterns

- Large opponent replies persisted across the screen replays: `PLatOON` 88, `STAINER` 94, `BURRERS` 85, `SAGAMeN` 73, and `EDUCATOR` 72.
- Seed `20264059` replay ended at −156 after opponent replies `STAINER` 94 and `BURRERS` 85.
- Seed `20264057` replay ended at −85 after `PLatOON` 88.
- Seed `20264060` replay ended at −82 after `BRUNETTE` 64 and `KaIF` 73.
- Replay outcomes differ from panel outcomes on the simming opponent, so these are diagnostic trajectories rather than causal attributions.

## Gates and provenance

- Pre-change pytest: 434 passed, 1 skipped (381.65s).
- Focused tests: 33 passed in 52.04s.
- Release maturin build succeeded; Rust library tests: 11 passed.
- Post-change pytest: 435 passed, 1 skipped (389.45s).
- Transfer sources: Šolak and Vučković, [*Time Management During a Chess Game*](https://journals.sagepub.com/doi/10.3233/ICG-2009-32403); Guga et al., [*Time Management in a Chess Game through Machine Learning*](https://cis.temple.edu/~jiewu/research/publications/Publication_files/Paper_Guga.pdf). No code or chess data was copied.

Next: change the mechanism after this crushed result; do not reuse EX-227 seeds.

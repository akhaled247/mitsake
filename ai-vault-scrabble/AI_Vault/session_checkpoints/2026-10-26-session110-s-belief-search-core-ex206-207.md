---
title: Session 110 — S-BELIEF-SEARCH-CORE open, EX-206/207/221 evidence
agent_load: default
---

# Session 110 — EX-206 crushed, EX-207 ambiguous, EX-209 queued

**Date:** 2026-10-26. **Phase:** `S-BELIEF-SEARCH-CORE` (M-216–M-223) **ACTIVE**. **Rev:** 5d166e3 + working tree.

## Delivered this session

- **M-216:** environment recovered — project venv is `ai-vault-scrabble/.venv` (mitsake has NO venv); `maturin develop --release` needs `$env:VIRTUAL_ENV` set; PowerShell `&&` unsupported. Baseline pytest 393p/1f (phase-pin test) → fixed pin → full gate **398 passed, 1 skipped** after changes.
- **M-217:** `traces/EX-182-baseline-timeline.jsonl` (240 turns/10 games) + `EX-182-baseline-timeline_inflection_summary.json`. Loss patterns: midgame lead loss (20263418 +85→−36; 20263411 +56→−59), two games enter late already crushed, cap-hit ~30%. Replay drift vs panel JSON confirmed (M-147).
- **M-218:** [`M-218_external_mechanism_survey.md`](../experiments/M-218_external_mechanism_survey.md) — Macondo sim/inference/EG mechanisms, Quackle, MIT crate `scrabble` (sequential halving pattern), GPL license caveats.
- **M-219:** EX-206 prereg + seed blocks registered (`20263711+`, M-221 guardrail `20263721+`, EX-207 `20263731+`, EX-208 `20263741+`).
- **M-220:** rust-native `search_depth2_inner_eval` knob (score | static_equity | equity_select | equity_charge): inner reply/counter select via `generate_plays_best_static_equity` (score + leave); opp post-draw rack charge in value (charge modes). `best_play_static_equity` exposed for parity. Tests: `tests/test_m220_depth2_inner_equity.py` (6 green). CLI `--search-depth2-inner-eval`; JSON echo wired.

## Panel evidence (all vs `macondo-simming` unless noted)

| EX | Mode | n | Mean (95% CI) | Gate |
| --- | --- | --- | --- | --- |
| EX-206 | select+charge | 5 | **−47.4** (−121.0..+26.2) | **CRUSHED** → no confirm |
| EX-207 | select only | 5 | +14.2 (−57.7..+86.1) | not crushed → confirm |
| EX-207 | select only | 10 | **−2.8** (−62.4..+56.8) | **AMBIGUOUS** |
| M-221 | select only vs hasty-cgp | 5 | +19.4 (−34.7..+73.5) | no collapse |
| EX-209 | sequential halving | 5 | **+78.8** (+18.0..+139.6) | SC-RUN best-ever |
| EX-209 | sequential halving | 10 | **−15.7** (−68.5..+37.1) | **AMBIGUOUS** — 5g not reproducible |

**Attribution:** the opp post-draw rack charge was harmful (Δ≈−60 vs selection-only). Equity-only inner selection ≈ baseline within noise. SH shows real diagnostic gains (cap-hit ↓, ms/decision ↓) but its 5g mean did NOT reproduce on the same-seed 10g confirm (+78.8 → −15.7).

## Determinism finding (now the blocking science issue)

Same-seed re-runs diverge (SC-RUN vs confirm games 1–5 differ completely). Both seats are wall-clock nondeterministic: our ms-cap trial mix + Macondo SIMMING_BOT's time-budgeted sims. 10g panels cannot resolve a +15–25 true edge (CI half-width ±55); the significant_win gate needs a ≥ +40–50 edge or a deterministic harness.

## Rung 13

**BLOCKED.** Pooled family estimate ≈ **+15** vs simming (even match). Ledger: EX-178 +21.9, EX-182 +15.3 (lead court), EX-207 −2.8, EX-209 pooled +15.8 — all ambiguous.

## Session 111 addendum (2026-10-27)

- **M-222 determinism memo** ([`M-222_determinism_quantification.md`](../experiments/M-222_determinism_quantification.md)): same-seed paired panels (EX-209 SC-RUN vs confirm) differ by SD ≈ 94 per game — run noise dominates seed sampling; 10g gate needs a ≥ +40 true edge. Adopted policy: 5g SC-RUNs only gate crushed-regressions; only 10g+ panels classify.
- **EX-210** (`search_depth2_peg1_worlds`, one-in-bag deterministic world enumeration; Macondo 1-PEG parity): SC-RUN −1.4, 10g confirm **−13.1 (−71.2..+45.0)** — **ambiguous**; kept as engineering, **not promoted**.
- **M-218 addendum** (survey agent, source-verified): Macondo runs `MinSimPlies: 5`, up to 100 roots, Stop99 UCB/LCB early-stopping, EG/PEG phase routing, and `UseOppRacksInAnalysis: true` (its sims see our true rack). Quackle inference is TODO; MIT borrowables: Wolges lane caching + paired-world racing; `scrabble` crate cited via crates.io (repo 404).
- **Full gate after all changes: 405 passed, 1 skipped.**

## Family ledger conclusion (rung 13)

Every mechanism tested (EX-182 baseline, EX-207 equity_select, EX-209 SH, EX-210 PEG-1) lands at ≈ **+15 ± 55** — the court class is roughly **even** with `macondo-simming`. Single surgical mechanisms cannot clear the 10g gate under M-222 run noise.

## Session 111b addendum (2026-10-27, depth-4 campaign)

- **M-224 microbench** (`scripts/profile_movegen_primitives.py`): full movegen **1.19 ms**, cross-masks 0.135 ms, uncapped depth-2 decision 714 ms ⇒ per-trial overhead ≈ 7.4 ms — gen cost was never the bottleneck.
- **EX-211/212/213 (depth-4 family):** implemented `search_rollout_depth=4` rust-native (ply-loop trial; depth-2 bit-identical, parity suites green). Depth-4@trials=4 confirm **−21.8** ambiguous; @trials=8 SC-RUN **−45.4** crushed; +equity-select inner SC-RUN **−103.6, 0–5** crushed. **The depth-4 family is falsified** — deeper horizons compound inner-model error; the clock is never the limiter (278–692 ms/decision, 0 cap-hits). Results: `EX-211_EX-212_depth4_results.md`, `EX-213_scrun_results.md`.
- Inner-eval knobs now valid at depth 4 (validation relaxed); full knob suite 14 green.
- Seeds registered through `20263800` (EX-211 `20263771+`, EX-212 `20263781+`, EX-213 `20263791+`).

## Session 112 addendum (2026-10-27)

- **Timeline passthrough debt PAID:** `game_timeline_replay.py` now accepts `--inner-eval`, `--sequential-halving`, `--peg1-worlds`, `--rollout-depth`, `--trials`, `--candidates`, `--ms-cap`; overrides echo into the `court` record. Dry-run + consumer tests green; full gate **408 passed, 1 skipped**.
- **Depth-4 forensics (owed post-mortem):** `traces/EX-211-depth4-timeline.jsonl` (241 turns/10 games, knob-court replay) + `EX-211-depth4-timeline_inflection_summary.json`. Replay mean −2.2 (M-147 drift from panel −21.8); losses show **avg 91-point max single-turn drops** — the depth-4 value model selects more exposed moves (junk-simulated horizons justify aggressive opens). Depth-4 falsification is now forensically closed.
- **EX-214 preregistered** (Stop99-lite wide-root adaptive early stopping, block `20263801+`): the last untested allocation design; implementation notes in the prereg. If ambiguous, loop pivots to rollout-model repair (per-ply residual rack re-sampling) or the 20–40g registry panel on EX-182.

## Session 112b addendum (2026-10-27, EX-214 closes the allocation tree)

- **EX-214 Stop99-lite** (k=100 screen → confirm top-12, depth-2, cap 1200): SC-RUN −17.6; 10g confirm **−48.8 (−102.0..+4.4), 3–7** — ambiguous by the letter, strongly loss-leaning; cap-hit 44% (screen clock-stressed). Results: `EX-214_scrun_results.md`, `EX-214_confirm_results.md`.
- **Campaign synthesis (EX-206→EX-214):** the frozen **EX-182 court is the local optimum** of this engine generation — inner-eval, effort allocation (SH, Stop99), 1-PEG, and depth-4 perturbations all measure equal or worse. Full table in `EX-214_confirm_results.md`.
- **Kept engineering (default-off, gate-green):** `search_depth2_inner_eval` (score | static_equity | equity_select | equity_charge), `search_depth2_sequential_halving`, `search_depth2_peg1_worlds`, `search_rollout_depth=4`, `search_depth2_stop99`. All CLI-wired + JSON-echoed + timeline-replayable.
- **Full gate: 410 passed, 1 skipped.**

## Session 113 addendum (2026-10-27, EX-215)

- **EX-215** stochastic top-K equity reply (K=4, τ=10) on the EX-182 court: SC-RUN **−31.6**; 10g confirm **−21.7 (−102.3..+58.9), 4–6** — **ambiguous**. Cap-hit **0.448**. Artifacts: `EX-215_scrun_results.md`, `EX-215_confirm_results.md`, `traces/EX-215-timeline.jsonl` (232 turns).
- Full gate after reply-topk: **412 passed, 1 skipped**.
- Timeline script now also accepts `--reply-topk`, `--reply-tau`, `--stop99`.
- Rung 13 **BLOCKED**. Next: cheaper reply distribution as a new EX, or the registered 20g EX-182 measure panel (`20263821+`). Do not retune K/τ on this block.


## Loop

```text
LOOP|initiative=NWL23-MACONDO-ELITE|phase=S-BELIEF-SEARCH-CORE|status=ACTIVE|open_tasks=3|blocked=rung13|next=M-222|last_slice=M-221|last_gate=PASS
```

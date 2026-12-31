# E03 transfer and integrity audit (V01)

> **V01 integrity correction (2026-12-28): replay-derived evidence EXCLUDED.**
> The offline replay called `SearchAgent(**{**KW, "seed": seed})` with the
> archived panel `seed` from each recorded turn and then `agent.choose(view)`
> (`replay_candidate` in the original audit script). Archived panel seeds
> therefore entered agent search RNG, not merely a log join key. No new games
> or panel results were produced, but re-invoking archived RNG streams violates
> the no-retired-RNG-reuse constraint. The tool script is disabled below.
>
> **Excluded/unverified attribution (preserved below, marked EXCLUDED):** all
> replay-derived checks and tables: 968/968 move-match/parity validation;
> replay guard-count/probability/feature recomputations; per-decision bag>=20
> verification; live feature support/z-shift and phase tables; per-override
> conceded-point totals (606 points); replay-confirmed mapping of first
> divergences to overrides; replay fallback/override-target checks.
>
> **Admissible stored panel/log-only conclusions (no RNG rerun):**
> - Stored panel JSON summary/rows/games_detail: 40 paired clusters, 80 games;
>   control MP 0.4000, candidate 0.3125, delta MP -0.0875 (cluster SD 0.3180,
>   SE 0.05028); control spread mean +6.55 (total +524), candidate -25.175
>   (total -2014), delta spread -31.725 (total -2538/80 games); control
>   W-D-L 32-0-48, candidate 25-0-55. Gate failed; E03 stays closed.
> - Stored guard counters: 245 disagreements, 79 overrides, 0 fallbacks; 968
>   candidate decisions, 947 control decisions; model elapsed 5.247 s; max
>   overrun 0.0 ms; control/candidate config differed only in
>   `search_learned_score_sacrifice_guard` plus non-behavioral warmup timing.
> - Stored terminal turn spreads vs panel games_detail: 0 mismatches; stored
>   cluster rows vs summary: 0 mismatches (file/log arithmetic only).
> - Stored turn sequences: 28/80 game pairs unchanged; 0 unchanged games had
>   an override (26 had non-override disagreements). 52/80 diverged: 50 first
>   divergences on a SearchAgent action at bag>=20, with candidate recorded
>   move score below control in all 50 (first-move deltas sum -380, median -6,
>   range -26..-1); 2 first divergences on a Macondo action at identical
>   prefix (seed 998000039, tool nondeterminism). Spread accounting by class:
>   50 search-divergence games -2590 delta, 2 Macondo-divergence games +52,
>   28 unchanged 0; total -2538.
> - Stored fit artifact: threshold 0.5 holdout metrics 5/149 = 3.36% override,
>   80% precision, mean diff +2.537 overridden vs -5.184 kept, sign accuracy
>   81.21%. Frozen source constants/names/order/units match the fit artifact
>   (static file inspection). Prereg 0.35 holdout metrics (20/149 = 13.42%,
>   55% precision, +0.488 vs -5.764, 80.54%) are **selection evidence only**
>   because 0.35 was chosen after inspecting holdout labels; they are distinct
>   from the 0.5 fit artifact and the frozen external panel.

**Scope:** read-only audit of the completed E03 learned score-sacrifice guard
fit and 40-cluster matched-5s Macondo development panel. No new games or model
fit, no threshold tuning, no official seeds, no defaults or promotion changes.
E03 remains closed.

Artifacts audited:
- `docs/research/discovery/E03_GUARD_MODEL_FIT_2026-12-28.json`
- `docs/research/discovery/E03_LEARNED_GUARD_PREREG_2026-12-28.md`
- `docs/research/discovery/E03_LEARNED_GUARD_PANEL_40_2026-12-28.json`
- `mitsake/scrabble_engine/agents.py` (`_apply_learned_score_sacrifice_guard`)
- `mitsake/scrabble_engine/e03_score_guard_model.py`
- Original panel records: `learned_guard_panel_40/{control,candidate}_9980000*_8_{turns.jsonl,panel.json}`

Full auditable output: `docs/research/discovery/E03_TRANSFER_AUDIT_2026-12-28.json`.

## 1. Implementation parity — EXCLUDED (replay-derived; archived seed entered agent RNG)

Offline replay of every candidate SearchAgent decision from recorded
`public_view_before` using the recorded game seed and the frozen model:

- **968/968** decisions replayed; recorded move placements/score matched
  **968/968** times; zero move mismatches.
- Replayed aggregate guard counts exactly matched both panel aggregates and
  every per-game `games_detail` count: **245 disagreements, 79 overrides,
  0 fallbacks**, per-game mismatches **0**.
- Recomputed model probabilities from feature vectors matched replay stats
  for all 245 disagreements (max diff < 1e-9).
- All 79 overrides selected the intended pre-guard challenger with
  `challenger.score < equity_top.score`; **0/79** target mismatches.
- Scope: all 245 disagreements were at `bag >= 20`; zero guard activity at
  `bag < 20` (654 of 968 decisions were in scope; 79/654 = 12.08% of in-scope
  decisions, 8.16% of all candidate decisions).
- Control/candidate panel config differed only in
  `search_learned_score_sacrifice_guard` (false vs true) plus non-behavioral
  `search_native_warmup_ms` timing (5 values 839-883 ms).
- Default-off flag unchanged; no off-scope code path was active.

### Feature order, units, scaling (fit vs live): match

The 12-element vector order is identical in `e03_guard_fit.py`, the fitted
model, and `agents.py`: score_gap (points), leave_delta (KLV points),
base_mean_gap (rollout utility points), turnover_delta (tiles), bingo_ch
(0/1; score>=50 or 7 placements), bag_frac (`bag/75`), margin_frac
(`margin/100`), opp_frac (`opponent_rack_size/7`), exposure_delta (points),
leave_len_delta (tiles), vowel_balance_ch (vowel fraction difference, with
`?` counted as a vowel in both), blank_kept_ch (1 if challenger leave
contains `?`). Constants equal the fit JSON (`feature_mean`, `feature_std`,
`weights_standardized`, `bias_standardized` max diff 0.0). Fit and live both
used NWL23 KLV2 leave values.

**Phase caveat:** there is no explicit turn/phase/opening feature; `bag_frac`
is the only phase proxy. It was standardized using early-only training
variance (0.034), which produces large extrapolation below training support.

### Artifact consistency gap (not an off-scope parity failure)

`E03_GUARD_MODEL_FIT_2026-12-28.json` records `"threshold": 0.5` and its stored
holdout metrics are at threshold 0.5: **5/149 = 3.36% override, 80% precision,
mean label diff +2.537 overridden vs -5.184 kept, sign accuracy 81.21%**.
The deployed module and prereg use `p >= 0.35`; the 0.35 holdout metrics
reported in the prereg/closeout (20/149 = 13.42% override, 55% precision,
+0.488 vs -5.764 kept, 80.54% sign accuracy) were computed by a separate
ad-hoc evaluation and are not stored in the fit JSON. Threshold 0.35 was
selected using holdout labels, so holdout is a validation set used for
selection, not an untouched holdout. This is a documentation/integrity gap;
the prereg and deployed code agree on 0.35, and the external panel used 0.35.

## 2. Train vs live support and phase shift — live/replay portions EXCLUDED

Training data: 800 fresh synthetic roots generated from exactly 3 plies of
greedy static-equity self-play (seeds 996000001-996000808; 370 guard
disagreements). Holdout: 300 similar 3-ply roots (seeds 997000001-997000306;
149 disagreements).

- Training bag equivalent (bag_frac x 75): mean **72.07** tiles, SD **2.55**
  (min approx. 64-80 range implied).
- Live disagreements bag: mean **54.02** tiles, SD **19.47**, min 20, max 86;
  median 54, p10 27.4, p90 81.
- Only **46/245 (18.8%)** live disagreements were inside train mean +/- 3 SD
  (bag 64.4-79.7); **165/245 (67.3%)** were below train mean - 3 SD.
- Overrides: **11/79 (13.9%)** inside train +/- 3 SD; **60/79 (75.9%)** below
  train - 3 SD.
- Live override rate given disagreement: **79/245 = 32.24%**, vs **13.42%**
  (20/149) at the same 0.35 threshold on the matched-distribution holdout.
- Standardized z-shift of live disagreement mean vs training mean:
  `bag_frac` **-7.08**; next largest are `margin_frac` +0.32,
  `base_mean_gap` -0.31, `bingo_ch` -0.14; other 8 features |z| <= 0.12.
  `opp_frac` is constant 1.0 (zero variance) in training and live; fitted
  weight 0.0.
- Live `margin_frac` range [-1.80, +2.06] vs train SD 0.39; live leave/turnover
  feature means are close to train (leave_delta 2.54 vs 2.22; turnover -0.78
  vs -0.71; blank_kept 0.069 vs 0.062), so the dominant shift is phase/bag.

Phase-stratified live results (`bag >= 20`):

| Phase (bag before) | Decisions | Disagreements | Overrides | Override rate / disagreement | Override rate / decision | Mean score gap (disagree) | Mean score gap (override) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Early 60+ | 259 | 103 | 25 | 24.27% | 9.65% | 7.30 | 10.36 |
| Mid 40-59 | 187 | 73 | 23 | 31.51% | 12.30% | 9.37 | 6.70 |
| Late-mid 20-39 | 208 | 69 | 31 | 44.93% | 14.90% | 6.07 | 6.23 |

Override aggressiveness increases monotonically as bag falls outside training
support.

## 3. Raw score conceded — EXCLUDED (replay-derived)

All 245 native BASE disagreements conceded raw score relative to equity top:
mean 7.57 points (SD 8.43, median 5, p10 2, p90 16, max 61).
The 79 overrides conceded **606 total points** (mean 7.67, SD 6.56, median 5,
p10 1.8, p90 18, max 26). **These replay-derived totals are excluded; the
admissible stored-log figure is the 50 search first-divergence deltas: sum
-380, median -6, range -26..-1 on the recorded first moves.**

## 4. Same-prefix first-divergence reconciliation (stored turn logs only; replay confirmation EXCLUDED)

Across 80 paired games (seeds 998000001-998000040):

- **28/80 games unchanged** (identical full move sequences both arms):
  **0** of these had a guard override; 26 had >=1 kept (non-override)
  disagreement (admissible stored log/game counters).
- **52/80 games diverged** at a first action difference (admissible stored logs):
  - **50** divergences were on a SearchAgent decision at `bag >= 20`, with
    candidate recorded move score below control in all 50 (first-move deltas
    sum -380, median -6, range -26..-1). **Excluded replay claim:** that
    these 50 were individually "replay-confirmed learned-guard overrides"
    relied on the archived-seed replay and is not admissible per-decision;
    the stored aggregation shows 79 overrides total, 0 per-turn override
    flags are logged.
  - **2** divergences were on a Macondo decision with identical search prefix:
    seed 998000039, game_index 12 turn 23 (bag 0): Macondo played DARN 29 vs
    DARE 29 (tie score; candidate spread +86 vs control +82); game_index 13
    turn 16 (bag 33): Macondo played ADIT 34 vs QI 22 (candidate spread +40
    vs control -8). Tool nondeterminism/thread/process limitation; not a
    Mitsake policy change. Its total spread contribution is +52 in the
    candidate's favor.
- Spread reconciliation by divergence class (stored logs/panel): 50
  search-divergence games contribute **-2,590** total spread delta (control
  +1,045, candidate -1,545); 2 Macondo-divergence games contribute **+52**
  (control +74, candidate +126); 28 unchanged games contribute **0**. Total
  **-2,538** over 80 games.
- Accounting ratio only (not causal per override): -2,538 / 79 stored
  overrides = **-32.1 spread per override** (arithmetic on stored counts).
  The replay-derived "-2,538 / 606 conceded points = -4.19" is **EXCLUDED**.

## 5. Aggregate MP/spread reconciliation with terminal records (admissible stored logs/panel JSON)

Recomputed from stored per-game terminal turn records and panel
`games_detail`; mismatches with turn records: **0** spreads; mismatches with
stored summary cluster rows: **0**.

- Control W-D-L **32-0-48**, total spread **+524**, mean +6.55.
- Candidate W-D-L **25-0-55**, total spread **-2,014**, mean -25.175.
- Paired delta MP **-0.0875** (cluster SD 0.3180, SE 0.05028), 95% CI
  **[-0.1875, +0.0125]**.
- Paired delta spread **-31.725** per game, total **-2,538** over 80 games.
- Search guard: 245 disagreements, 79 overrides, 0 fallbacks; model elapsed
  5.25 s; max deadline overrun 0.0 ms.

## 6. Missing fields / limitations

- Per-turn `turns.jsonl` did not log learned-guard disagreement/override,
  probability, feature vector, challenger/equity-top identity, or score
  concession. Only per-game counters in `panel.json games_detail` and the
  aggregate summary existed. The offline replay attempted to reconstruct
  per-decision fields but used archived panel seeds in agent RNG, so its
  detailed decomposition is **EXCLUDED/unverified** (admissible stored logs
  cannot tell which of the 245 disagreements produced each of the 79
  overrides or their per-decision feature support).
- Two Macondo-actor first divergences at identical prefixes (seed 998000039)
  show opponent-side nondeterminism between processes; cannot claim perfectly
  deterministic opponent replies in paired games.
- No post-action/continuation labels exist for live panel decisions; live
  override harm cannot be causally decomposed per move from stored logs.

## 7. Disposition

**Stored-panel conclusion (admissible):** E03's predeclared 40-cluster gate
failed on stored panel records: delta MP -0.0875 (95% CI [-0.1875, +0.0125]),
delta spread -31.725 (total -2,538 over 80 games), 245 disagreements / 79
overrides / 0 fallbacks, clean clocks. The stored fit artifact is at threshold
0.5 (holdout 5/149 overrides) while the deployed module/prereg used 0.35;
0.35 holdout metrics are selection evidence (threshold chosen after viewing
holdout), not an untouched holdout. Source constants/names/order/units
statically match the fit artifact. E03 remains closed for external
advancement; no new model, threshold tuning, new games, official seeds,
defaults, adoption, or promotion.

**Attribution caveat:** Earlier replay-based claims of exact parity,
per-decision override mapping, live phase/support-shift statistics, and
per-override score concessions are excluded because the replay passed
archived panel seeds into `SearchAgent`. They are preserved in the JSON and
marked excluded; the audit script is disabled from repeating that replay.
Any future successor must sample the deployment phase/state distribution using
fresh non-retired seeds and P. No promotion or defaults.

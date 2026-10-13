# EX-013 results — equity-aligned rollout utility on max_score reply path (session 11)

## Preregistration and hypothesis

- Preregistration: `EX-013_rollout_equity_utility_preregistration.md`
- Hypothesis **HY-014:** On the default `reply_eval="max_score"` path, scoring each search trial as `equity(our_move) − max_opponent_immediate_score` (instead of `move.score − reply_score + leave`) improves match strength vs `HeuristicAgent` without correctness regressions.

## Artifacts analyzed

| Role | File | `search_rollout_utility` | Games | Recorded in JSON |
| --- | --- | --- | --- | --- |
| Primary control | `EX-013_search_vs_heuristic_control_2026-10-11.json` | `legacy` | 40 | yes |
| Primary treatment | `EX-013_search_vs_heuristic_treatment_2026-10-11.json` | `equity_minus_reply_score` | 40 | yes |
| Python control (replication) | `EX-013_search_vs_heuristic_control_python_2026-10-11.json` | `legacy` | 40 | yes |
| Python treatment | — | — | — | **not present** |

Shared settings (all complete primary/python-control files): `agent_a=search`, `agent_b=heuristic`, seed base `20261010`, indices `0..39`, `candidates=6`, `trials=4`, `search_exact_endgame=true`, `search_reply_eval=max_score`, `endgame_mode=wespa_double`, lexicon `enable1` (168,551 words), `git_revision=dc410acde4bfae295a8e3d25a2773bb8c4a2615b`.

`match_eval` does **not** record `SCRABBLE_NATIVE` or movegen backend. Fast primary arms averaged **~4.8 s/game** wall time; the Python control replication averaged **~34.5 s/game** on the same 40 seeds — consistent with native-accelerated max-score reply generation on the fast runs, but backend identity is **not proven** from artifacts alone.

## Raw-data verification

For each artifact, per-game `spread_a`, `outcome_a`, wins/draws/losses, and summary fields were recomputed from `games_detail` using the same formulas as `scrabble_engine.benchmark.summarize` (SE of the mean for spreads and score-rate). **All top-level summaries match recomputation** for the three files present.

**Pairing (primary control vs treatment):** For all 40 indices, `seed` and `agent_a_starts` match; alternation is even index → A starts, odd → B starts, with `seed = 20261010 + index`.

**Python control vs fast control:** All 40 paired spreads (and scores) are **identical** — outcomes are reproducible across the slow and fast control runs; only wall times differ.

**Relation to EX-012:** Fast EX-013 control is **byte-for-byte identical** to EX-012 control on all 40 games (same `legacy` rollout and `max_score` reply). EX-013 treatment is a **different** intervention from EX-012 `max_equity` reply (only 3/40 games share the same spread as control; EX-012 treatment changed many more lines).

## Paired analysis method

For each game index `i`, Δᵢ = spread_a(treatment) − spread_a(control) on the same `(seed, agent_a_starts)`.

- Paired mean Δ = (1/n) Σ Δᵢ
- Paired SE = √(s²/n) with sample variance s² of Δᵢ (df n−1)
- 95% CI: paired mean ± 1.96 × paired SE (normal approximation, as in prior experiment reports)

Score-rate and spread CIs for each arm are the unpaired summaries over 40 independent games (alternating start), not paired intervals.

## Results

### Per-arm (40 games, search as agent A)

| Variant | W–D–L | Score-rate (95% CI) | Mean spread (95% CI) | Total wall (s) | Mean wall (s/game) |
| --- | --- | --- | --- | --- | --- |
| Control (`legacy`) | 17–0–23 | 0.425 (0.27–0.58) | −30.95 (−61.35, −0.55) | 191.1 | 4.78 |
| Treatment (`equity_minus_reply_score`) | 18–0–22 | 0.450 (0.29–0.61) | −28.83 (−60.60, +2.95) | 193.9 | 4.85 |

### Paired spread change (treatment − control)

- Mean **+2.125** (SE **3.79**, 95% CI **−5.30 to +9.55**)
- Only **3** of 40 games differed in spread (37 ties on identical playouts):
  - index 3 (seed 20261013): Δ −36 (−114 → −150)
  - index 10 (seed 20261020): Δ +144 (−9 → +135)
  - index 25 (seed 20261035): Δ −23 (−30 → −53)

### Runtime (preregistered regression check)

Mean wall time treatment vs control on the same seeds: **+1.5%** (well below the **15%** cap).

## Acceptance criteria (preregistered, unchanged)

| Criterion | Threshold | Result |
| --- | --- | --- |
| Primary adoption | Paired mean Δspread ≥ **+12.0** **and** wins + 0.5×draws ≥ **22** | **Not met** (+2.13; **18** wins) |
| Inconclusive band | Positive Δ &lt; 12 or wins **18–21** | **Applies** (18 wins, +2.13 &lt; 12) |
| Reject | Δ worse or wins ≤ 17 | Not triggered |
| Pytest / legality | Full suite; no new illegal moves in histories | **72 passed**, 1 skipped (Python and `SCRABBLE_NATIVE=1`) |
| Wall time | Treatment mean ≤ +15% vs control | **Pass** (+1.5%) |

## Python replication arm

`EX-013_search_vs_heuristic_control_python_2026-10-11.json` is **complete** (40/40) and confirms game outcomes match the fast control. **`EX-013_search_vs_heuristic_treatment_python_*` was not found** and was not run in this closure task. Independent confirmation of the **treatment** on the Python path is **not required** to close the primary paired comparison: both primary arms are complete, pairing is verified, and no `match_eval` jobs were running at closure (only `web_server`).

## Backend and reproducibility limitations

- JSON artifacts do not log `SCRABBLE_NATIVE`; fast vs Python wall times **suggest** native max-score movegen on primary runs but do not **prove** both primary files used the same environment flags.
- All three files share one `git_revision`; uncommitted engine changes after that commit are not reflected in the artifact metadata.
- Strength numbers are on **ENABLE**, not CSW24; search still loses to heuristic on average.

## Decision

**Outcome: inconclusive** under preregistration. Default **`rollout_utility="legacy"`** retained (**D-013**). Treatment remains available via `match_eval --search-rollout-utility equity_minus_reply_score` (and `SearchAgent` constructor). This is **not** evidence of a proven strength improvement; the paired point estimate (+2.1) is far below the +12 adoption bar and only three games changed move choice.

**Separate from EX-012:** EX-012 varied opponent **reply** evaluation (`max_equity`); EX-013 varied **our** rollout utility with `max_score` reply unchanged. Do not combine the two flags when interpreting results.

## Commands (primary arms)

```text
python -m scrabble_engine.match_eval --agent-a search --agent-b heuristic --games 40 --seed 20261010 --search-reply-eval max_score --search-rollout-utility legacy --json-out AI_Vault/experiments/EX-013_search_vs_heuristic_control_2026-10-11.json
python -m scrabble_engine.match_eval --agent-a search --agent-b heuristic --games 40 --seed 20261010 --search-reply-eval max_score --search-rollout-utility equity_minus_reply_score --json-out AI_Vault/experiments/EX-013_search_vs_heuristic_treatment_2026-10-11.json
```

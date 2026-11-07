# EX-253 results — lower-quartile CVaR root selection

**Disposition:** exploration confirm ambiguous; reject CVaR as a promoted/default selection rule. Rung 13 remains blocked. The exploration confirm does not clear the rung; formal promotion still requires a fresh EX-182-court confirm.

## Preregistered court and implementation

Treatment used Rust depth-2 search, 6,000 ms per decision, 12 root candidates, 64 requested trials, `equity_score_union`, uniform opponent racks, max-score reply, legacy utility/transition, exact endgame threshold 6, flat clock, and the existing score-sacrifice guard. Its one change was `search_depth2_objective=cvar25`: select by empirical lower-quartile CVaR over complete candidate samples after at least two candidates reached 16 complete samples. Incomplete fallback trials were excluded. Control used the same court and spread-mean selection.

The formal EX-182 court remains Rust depth 2 at 1,200 ms, 12 candidates, and 8 trials. EX-253 therefore used five times the per-decision time cap and eight times the requested trials. Exploration evidence cannot promote a rung.

## Verification

- Pre-change full pytest: 467 passed, 1 skipped (recorded before EX-253 implementation).
- Rust release tests after implementation: 34 passed.
- `maturin develop --release`: succeeded with `VIRTUAL_ENV=C:\GitHub\scrabble\ai-vault-scrabble\.venv`.
- Post-change full pytest: **469 passed, 1 skipped in 484.61s**.
- The five panel blocks ran serially after pytest. No pytest overlapped a Macondo panel.
- Panel JSON reports git revision `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; the worktree was dirty, so this revision does not contain the experimental code.

## Panel results

| Block | Seeds | Games | Mean spread (95% CI) | Score rate | Cap-hit fraction | Full / fallback trials | CVaR active / decisions | Eligible candidates total | Mean-fallback decisions | Wall seconds |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| CVaR treatment screen | 20264901–05 | 5 | **+41.2** (−49.1 to +131.5) | .40 | .4516 | 49,321 / 14,551 | 56 / 62 (90.3%) | 993 | 0 | 1,965.7 |
| Spread control screen | 20264906–10 | 5 | **−11.0** (−75.3 to +53.3) | .60 | .3966 | 55,433 / 9,207 | 0 / 58 | 0 | 0 | 1,581.6 |
| CVaR treatment exploration confirm | 20264911–20 | 10 | **−29.9** (−61.7 to +1.9) | .40 | .5294 | 99,573 / 28,171 | 115 / 119 (96.6%) | 1,992 | 0 | 2,344.1 |
| Spread control exploration confirm | 20264921–30 | 10 | **−30.5** (−78.0 to +17.0) | .40 | .5678 | 96,617 / 34,519 | 0 / 118 | 0 | 0 | 3,798.7 |
| Hasty diagnostic guardrail | 20264931–35 | 5 | **−40.0** (−82.6 to +2.6) | .20 | .4355 | 49,805 / 12,531 | 56 / 62 (90.3%) | 952 | 1 | 303.3 |

At the same 6,000 ms exploration budget, the independent-seed screen difference was treatment minus control **+52.2** spread points (approximate 95% Welch CI −81 to +186). The 10-game exploration-confirm difference was **+0.6** (approximate 95% Welch CI −61 to +62). Treatment and control both finished 4–6 on the confirm. The estimates do not show a reliable CVaR gain. The treatment confirm was ambiguous, not significant-win; it is also not crushed by the preregistered screen criterion (`mean > −40`, score rate `> .15`). The guardrail's mean is exactly −40.0 and is a crushed 5-game diagnostic result; it does not alter the rung decision.

The treatment screen passed both continuation gates: it was not crushed and CVaR was active on 90.3% of decisions. The treatment confirm also had sufficient activation, with an average of 16.74 eligible candidates per decision. CVaR used the current sample distribution rather than a rack or reply change. The confirm cap-hit fraction remained high at .5294, so the exploration cap was usually consumed. The per-rank cumulative candidate-sample vectors and complete/fallback totals are in each panel JSON's `search_diagnostics`.

## Replay forensics

Mirrored timelines were written for all 35 games:

- `traces/EX-253_treatment_screen_timeline.jsonl` (116 turns)
- `traces/EX-253_control_screen_timeline.jsonl` (123 turns)
- `traces/EX-253_treatment_confirm_timeline.jsonl` (241 turns)
- `traces/EX-253_control_confirm_timeline.jsonl` (245 turns)
- `traces/EX-253_guardrail_timeline.jsonl` (117 turns)

The replayed move sequences diverged in 33/35 games, including 9/10 treatment-confirm games and all 10 control-confirm games. Wall-clock search and Macondo simming are nondeterministic, so these are qualitative position clues, not reconstructions of the live panel decisions.

1. Opponent high-score moves remained frequent in treatment replays: treatment confirm seeds included VIBRANCE (70), HADJ (60), ACQUIREE (88), FUNKSTER (98), and ARENITE (75); seed 20264918 later had a 131-point ARENITE. The root tail objective did not remove bingo and premium-lane exposure.
2. Similar scoring pressure appeared in controls: replayed AERATION (77), FORBEARS (82), FINAGLES (65), SHOWTIME (70), and ENATIONS (59) across seeds 20264921, 20264922, 20264925, and 20264930. There is no replay evidence that CVaR uniquely suppresses the threat.
3. Good-looking tactical sequences did not predict the live result reliably. Treatment seed 20264917 was −76 live but +145 on replay; control seed 20264923 was +79 live but +296 on replay. This reinforces that the exploratory mean difference is noisy under two wall-clock agents.
4. Several live losses were not explained by a single opening bingo: for example, treatment seed 20264912 lost 76 while its replay showed multiple high-scoring replies, and control seed 20264929 lost 123 with several opponent 50+ scores. The repeated scoring opportunities, rather than only one rack event, remain a likely pressure point.

## Exact panel commands

All commands ran from `mitsake/` with `SCRABBLE_ENGINE=rust`, `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`, and `PYTHONUNBUFFERED=1`. The common arguments were `--search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-candidates 12 --search-trials 64 --search-candidate-pool equity_score_union --search-exact-endgame-tile-threshold 6 --search-reply-eval max_score --search-rollout-utility legacy --overwrite`.

| Block | Opponent | Seed | Games | Objective | JSON |
|---|---|---:|---:|---|---|
| Treatment screen | `macondo-simming` | 20264901 | 5 | `cvar25` | `bench-external/EX-253_treatment_screen_20264901_5games.json` |
| Control screen | `macondo-simming` | 20264906 | 5 | `spread` | `bench-external/EX-253_control_screen_20264906_5games.json` |
| Treatment confirm | `macondo-simming` | 20264911 | 10 | `cvar25` | `bench-external/EX-253_treatment_confirm_20264911_10games.json` |
| Control confirm | `macondo-simming` | 20264921 | 10 | `spread` | `bench-external/EX-253_control_confirm_20264921_10games.json` |
| Guardrail | `macondo-hasty-cgp` | 20264931 | 5 | `cvar25` | `bench-external/EX-253_guardrail_20264931_5games.json` |

## Decision and next step

Reject CVaR-25 root selection as the next promoted rule. Do not retune alpha or sample thresholds on these seeds. Preserve the implementation as an opt-in research objective only if needed for future composition; leave the champion and EX-182 court unchanged. Register a different, preregistered mechanism for EX-254 from the first fresh seed after `20264935`. Rung 13 remains blocked.

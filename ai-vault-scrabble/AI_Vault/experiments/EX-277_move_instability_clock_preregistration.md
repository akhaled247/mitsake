# EX-277 — root move-instability clock

**Status:** preregistered before implementation. **Date:** 2026-11-06. **Rung:** 13, discovery-only. **Source survey:** [M-308](M-308_chess_move_instability_clock_survey.md).

## Hypothesis and primary intervention

Chess engines use principal-variation instability to spend more time when the leading move changes during iterative deepening. EX-277 tests an original Rust adaptation for Scrabble rollouts: end a decision early only after repeated batches agree on a statistically clear root leader; otherwise continue evaluating all root candidates in equal batches until the leader stabilizes, the trial maximum is reached, or the hard 6,000 ms cap is reached.

Treatment-only scheduler rule, frozen before code:

1. Preserve the current static ranking and root candidate set (`equity_score_union`, 12 candidates). Evaluate candidates in equal rounds of four depth-2 trials per candidate (48 trials per complete round); preserve completion and fallback counts separately.
2. After at least four complete rounds, call a leader stable only if the same candidate has ranked first on the last three completed rounds **and** its current empirical mean exceeds the runner-up by more than `1.96 * sqrt(s1²/n1 + s2²/n2)`, using the sample variances of completed trial values for those two candidates.
3. If stable, stop the decision and select that leader. Otherwise continue with another equal round, up to 64 trials per root, until the 6,000 ms hard cap. If the cap interrupts a round, use all completed trials and select the greatest completed empirical mean; if no depth-2 trial completed, retain the existing legal static fallback.

The scheduler does not change the spread objective, rack distribution, candidate pool, opponent model, reply evaluator, or trial-value formula. No treatment threshold may be tuned on these seeds.

## Matched control and court

| Setting | Treatment | Control |
|---|---|---|
| Backend / opponent | Rust / `macondo-simming` | Rust / `macondo-simming` |
| Depth / candidates / trial ceiling | 2 / 12 / 64 per candidate | 2 / 12 / 64 per candidate |
| Candidate pool | `equity_score_union` | `equity_score_union` |
| Rack sampler / objective | uniform / spread | uniform / spread |
| Rollout workers | serial | serial |
| Rollout cap | 6,000 ms | 6,000 ms |
| Clock policy | `move_stability` | `flat` |
| Other policy | max-score reply, legacy utility and transition, uniform allocation/opponent model, exact endgame threshold 6, score-sacrifice guard | identical |

Use paired screens on `20266109-20266113`, with treatment and control run serially, each arm capped at two hours. Run only one strength arm at a time. Treatment flags: `--search-clock-policy move_stability`; control flag: `--search-clock-policy flat`. The exact full CLI will be recorded in results.

## Gates

- Before panels: focused tests for equal round accounting, deterministic stable-leader decisions, confidence-bound comparison, hard-cap interruption, fallback selection, Python configuration/CLI, and Rust/Python parity where applicable; build the release extension. Preserve all quality floors. Full pytest is not required solely by older workflow text when affected focused coverage and quality floors pass.
- Run both complete screens within their two-hour caps. Any incomplete screen is incomplete evidence. Correctness, legality, or tile-conservation failure ends the package.
- Treatment is crushed at mean spread `<= -40` or score rate `<= .15`; no confirm or guardrail follows a crushed screen.
- Treatment/control measured mean search compute must differ by no more than **5%** before a confirm or guardrail is eligible. Same configured cap alone does not establish matched compute.
- If both screens complete, treatment is not crushed, correctness holds, the paired treatment-minus-control screen mean is positive, and compute matches within 5%, run the paired exploration confirm on `20266114-20266133`, within a combined four-hour cap. Otherwise retire those conditional seeds without use.
- Run the `macondo-hasty-cgp` non-collapse guardrail on `20266134-20266138` only if the same eligibility gates pass; cap it at two hours.
- Replay every completed game with matching `move_stability` or `flat` flags. Replay is forensic only.

Report mean spread and 95% CI for each arm; paired mean and 95% paired t CI; W-D-L and score rate; wall time; mean/median/p90 per-decision compute; stable-stop and extension rates; leader changes; completed/fallback trials; cap hits; endgame diagnostics; actual panel-vs-replay move agreement; loss paths; git HEAD and dirty-tree state. Do not claim a rung clear from exploration results.

## Promotion and adoption boundary

No promotion panel or champion-default change is authorized by EX-277. Rung 13 remains frozen to the EX-182 Rust court and its registered significant-win confirm rule (mean spread at least +8 and 95% CI lower bound above 0). Any candidate package must be frozen and tested on fresh promotion seeds before adoption. No tuning on held-out promotion data.

## Provenance and reservations

The timing mechanism is adapted from the official Stockfish iterative-deepening time manager, which records best-move changes and adjusts allocated time ([source lines](https://github.com/official-stockfish/Stockfish/blob/master/src/search.cpp#L3096-L3128)). ProbCut was surveyed but not selected; see M-308. No third-party code or data is copied.

Seeds were registered in `docs/plan/benchmark-seeds.md` before this preregistration and before implementation: paired screens `20266109-20266113`; conditional paired 20-game exploration confirm `20266114-20266133`; conditional hasty guardrail `20266134-20266138`. Any panel run consumes its full registered block under the seed policy. Next fresh seed after these reservations: `20266139`.

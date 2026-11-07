# EX-270 preregistration — parallel candidate-board bingo strata

**Registered:** 2026-11-04. Seed blocks were registered first in `docs/plan/benchmark-seeds.md`. **Promotion:** none; formal rung-13 promotion remains frozen on EX-182.

## Hypothesis

Exact board-conditioned bingo racks can improve opponent-reply coverage if enough legal-bingo and non-bingo samples are evaluated per candidate. Four-worker independent rollouts should make 64 trials per candidate practical under a 5,750ms internal cap. The integrated treatment should improve `macondo-simming` spread over a matched four-worker, 64-trial uniform-rack control while respecting the same 6,000ms end-to-end decision deadline.

## Single integrated intervention

Treatment package: `search_depth2_rack_sampling=board_bingo_stratified` plus `search_parallel_rollouts=true`, with 64 trials per candidate. For each root candidate, compute exact legal bingo rack class mass from the candidate board and public unseen-tile counts. Draw 32 racks from the bingo class and 32 from its complement, and combine their rollout means using their exact hypergeometric masses. Run independent candidate/trial jobs on four workers and reduce completed results in stable candidate/trial order. All incomplete trial results use the established fallback; never renormalize around a class without recording it.

Control uses the same search court, 64 requested trials per candidate, four workers, and uniform opponent racks. Both arms share cooperative GADDAG deadlines, a 250ms finalization reserve, a 5,750ms internal search cap, and a 6,000ms end-to-end return deadline. This keeps deadline policy and throughput infrastructure out of the treatment contrast. Other kwargs: Rust, NWL23 `macondo-simming`, depth 2, 12 candidates, `equity_score_union`, max-score replies, legacy transitions/utility, uniform root allocator, spread objective, score-sacrifice guard on, exact endgame threshold 6. No posterior, objective, reply, allocator, or trial-policy overlay is enabled.

## Registered blocks and gates

Treatment and control reuse the same seeds within this experiment for paired comparisons; no seeds overlap prior experiments.

| Panel | Seeds | Gate |
|---|---|---|
| Treatment screen | `20265791–20265795` | Complete first, maximum 2h |
| Uniform control screen | `20265791–20265795` | Run serially, maximum 2h |
| Treatment exploration confirm | `20265801–20265820` | Conditional on complete screens, treatment not crushed, estimator/correctness gates pass, and matched compute |
| Uniform control exploration confirm | `20265801–20265820` | Paired to treatment under a combined 4h cap |
| Hasty-cgp guardrail | `20265821–20265825` | Conditional non-collapse diagnostic after eligible evidence |

Crushed screen: treatment mean spread `<= -40` or score rate `<= 0.15`; no confirms. A screen never clears a rung. For confirm eligibility, require zero illegal/missing returned moves or tile/transition failures; exact estimator mass and tiny-bag expectation tests; exact unbounded Rust/Python movegen parity; and treatment/control mean actual search time within 5% with both p99 return times `<= 6,100ms` and no more than 1% of decisions more than 100ms late. If any gate fails, stop promotion analysis, report the failure, and do not claim a matched strength comparison. If treatment screen is crushed, still finish the preregistered control screen; retire conditional confirm and guardrail blocks unused.

For eligible confirms, report paired seedwise spread differences and 95% CI alongside each arm's mean spread and 95% CI, score rate, actual wall and search compute, effective trials, cap hits, class mass/fallbacks, worker completion/reduction diagnostics, deadline overrun distribution, exact endgame statistics, and replay divergence. A significant-win EX-270 exploration result does not clear rung 13; only a separately preregistered EX-182 significant-win confirm can do so.

## Correctness and quality floors

Before code changes, run the required full pytest baseline. Implement focused Rust coverage for 64-trial class split, zero/one-mass support, exact hypergeometric weighting, exhaustive tiny-bag expectation, deterministic worker reduction, partial-cap fallback, and combined-mode validation. Verify native/Python movegen parity and treatment/control flag propagation through panel and replay. Build the Rust extension in release mode and run the full project pytest after changes. Do not weaken, delete, or skip any quality floor. Never overlap pytest with Macondo panels.

## Source and provenance

The integrated mechanism is motivated by Chaslot, Winands, and van den Herik, [“Parallel Monte-Carlo Tree Search” (2008)](https://doi.org/10.1007/978-3-540-87608-3_6), and González Romero, Alquézar, and Ramírez Flores, [*Heuri: a Scrabble Playing Engine Using a Probability-Based Heuristic* (2022)](https://upcommons.upc.edu/entities/publication/376d1660-562e-42bb-90ba-c45757b3bad3). No upstream code or data tables are copied. Local prior art: EX-234 (board-bingo stratification) and EX-238 (parallel rollouts) tested separately; EX-270 preregisters their interaction at 64 trials and the owner-approved 6-second exploration budget.

## Panel command template

Treatment (replace base seed with `20265791`, then `20265801` for confirm; adjust `--games` and output paths):

```powershell
$env:SCRABBLE_ENGINE='rust'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM='1200'
$env:PYTHONUNBUFFERED='1'
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --experiment-id EX-270-treatment-screen --macondo-opponent macondo-simming --base-seed 20265791 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 5750 --search-total-decision-deadline-ms 6000 --search-cooperative-movegen-deadline --search-decision-deadline-reserve-ms 250 --search-candidates 12 --search-trials 64 --search-candidate-pool equity_score_union --search-exact-endgame-tile-threshold 6 --search-depth2-rack-sampling board_bingo_stratified --search-parallel-rollouts --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\EX-270_treatment-screen_20265791_5games.json --overwrite --turn-jsonl-out ..\ai-vault-scrabble\AI_Vault\experiments\traces\EX-270_treatment-screen_20265791.jsonl
```

Control uses the same command and seeds, with `--experiment-id EX-270-control-screen` and `--json-out`/`--turn-jsonl-out` names set to the control arm, but omits `--search-depth2-rack-sampling board_bingo_stratified`. Confirm must explicitly mirror both flags and use the same confirm seed block; guardrail changes only the opponent and seed/output.

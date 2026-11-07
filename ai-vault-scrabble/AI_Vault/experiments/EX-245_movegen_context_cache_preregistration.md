# EX-245 preregistration: cached board-derived move-generation context

## Hypothesis and primary intervention

Repeated depth-2 reply generation on the same post-root-move board needlessly rebuilds board-only anchor and lane indexes. Reusing immutable board-derived context will reduce per-call overhead enough to complete more full rollout trials before the same hard decision deadline, improving candidate selection and rung-13 results at matched 6,000 ms compute.

The sole primary intervention is `search_depth2_movegen_context_cache=true`: precompute the anchor set and per-orientation/per-row anchor indexes once for each post-root-move candidate board, then reuse them for opponent reply generation across trials. No sampled rack, move legality, score, candidate value, candidate ordering, objective, or rollout semantics may change.

## Frozen exploration court

- Rust depth 2; 6,000 ms per-decision cap.
- 12 candidates, 64 requested trials, `equity_score_union`.
- Uniform opponent racks and trial allocation; legacy transition and utility; max-score inner reply; spread objective; score-sacrifice guard; exact endgame threshold 6.
- Treatment cache on; matched control cache off. All other kwargs and compute caps match.
- Official EX-182 promotion court remains unchanged at 1,200 ms, 8 requested trials, and the frozen options. EX-245 cannot clear rung 13.

## Correctness and performance gates before panel

1. Run full pytest before implementation; preserve every quality floor.
2. For deterministic test boards and randomized reachable boards/racks, old and cached move generation must return identical best placements, scores, and move counts. Include empty board, dense cross-checks, blanks, multi-tile plays, and no-legal-move cases.
3. Confirm the context contains no rack-dependent or lexicon-dependent state; verify that each trial sees the identical rack, masks, and trie inputs as the uncached path.
4. Add telemetry for contexts built, cache reuses, and elapsed move-generation time. Reuse must occur on the repeated-reply path; no stale context may survive a changed board.
5. Release native build, Rust tests, focused Python tests, and full pytest must pass before panels.

## Registered exploration panels

Fresh blocks were registered in `docs/plan/benchmark-seeds.md` before implementation and before this preregistration:

- Treatment screen: `20264591`–`20264595`, 5 games, maximum 2 hours.
- Matched-control screen: `20264596`–`20264600`, 5 games, maximum 2 hours.
- Treatment exploration confirm: `20264601`–`20264610`, 10 games if eligible.
- Matched-control exploration confirm: `20264611`–`20264620`, 10 games if eligible; combined treatment/control confirm capped at 4 hours.
- Treatment hasty-cgp guardrail: `20264621`–`20264625`, 5 games, non-collapse diagnostic only.

Use `SCRABBLE_ENGINE=rust`, `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`, and unbuffered panel output. Capture same-seed timelines for every completed game using the exact treatment flag. Stop a panel at its registered cap; a timeout consumes the block and partial output is not strength evidence. Do not run full pytest concurrently with Macondo.

## Analysis and decision rules

- Report treatment and control mean spread, 95% CIs, score rate, actual per-decision time, cap-hit fraction, full/fallback trial counts, and context reuse telemetry.
- Five-game screens are discovery only. Do not interpret a positive screen as a clear. Continue only if the treatment is not crushed, correctness/performance telemetry confirms the intended code path, and the screen does not show clear harm.
- Exploration-confirm signal requires treatment-minus-control mean spread at least +8 with 95% CI lower bound above 0. This motivates a separately locked promotion candidate; it does not clear rung 13.
- Formal rung 13 still requires a fresh preregistered significant-win confirm on the frozen EX-182 court: mean spread at least +8 and 95% CI lower bound above 0.
- Keep 3–5 loss patterns from completed treatment JSONL. If panel/replay divergences prevent reliable attribution, report the limitation.

## Baseline and provenance

The worktree is dirty at HEAD `24f491e`; that revision does not contain uncommitted EX-245 code. EX-244 is closed for fidelity failure. Source survey: [`M-260_scrabble_lane_context_survey.md`](M-260_scrabble_lane_context_survey.md). No source code or data is copied from Wolges.

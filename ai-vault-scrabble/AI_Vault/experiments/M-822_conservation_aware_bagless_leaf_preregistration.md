# M822 preregistration: conservation-aware bagless greedy leaves

**Primary family:** Evaluation/utility for endgame search. **Secondary:** Search structure and performance. **Status:** preregistered before implementation or M822 state capture. Default-off research feature only.

## Source mechanism and evidence

M821's fresh width24 diagnostic matched local pinned Macondo SIMMING actions on 7/8 positions versus 6/8 at width12, with equal median depth but a 1.256 geometric CPU ratio. M819 showed that candidate support was not the only source of disagreement: six of eight references were already available at width12, yet two were still not selected.

Pinned Macondo v0.13.9 source at dependency commit `8a2a24b89445e52162b37ff850e2c1f944fca797` routes bag-empty positions with `unseen <= 7` through `endgame/negamax/solver.go`; its default-enabled leaf playout is implemented in `endgame/negamax/heuristics.go`. The leaf completes a greedy game, but, when the opponent has stuck rack value, adjusts root-player continuation scores to conserve tiles. The stuck fraction is the opponent rack score unavailable in any legal play divided by total opponent rack score. Its conservation penalty uses the documented MAGPIE weights `7 * tiles_played + 2 * played_tile_face_value`, scaled by that fraction; the pass action receives the source-defined rack-value penalty. These heuristic adjustments guide the greedy leaf only; they do not change actual move scores or the terminal game utility. Macondo's MAGPIE-style internal move ordering is a separate opt-in mechanism and is explicitly not part of M822.

Mitsake's current `greedy_finish` picks the highest immediate score through the remaining game and has no stuck-tile conservation adjustment. Reimplement the described mechanism independently, with source attribution; Macondo and MAGPIE are GPL-3.0, and no source code may be copied.

## Hypothesis

At fixed width24, one worker, and the same 6,000ms bagless decision cap, a conservation-aware greedy leaf will improve agreement with local pinned Macondo SIMMING decisions by at least one position on a fresh eight-state cohort, without reducing median completed depth or increasing fallbacks. Failure of any of these directional conditions falsifies the registered local hypothesis; n=8 remains diagnostic rather than inferential.

## Frozen implementation and correctness gates

- Add a separate explicit `bagless_horizon_conservation` flag, false by default, accepted only with the existing bagless opt-in, width24, one worker, Rust, exact threshold6, depth2, `equity_score_union`, and 6,000ms cap. Control remains the same width24 route with the flag off. No production/panel defaults change.
- At each greedy leaf, compute opponent stuck fraction from legal placements on the current board and known opponent rack. For a rack face, mark it playable if it appears in any legal placement; blanks are playable if used as blanks. Stuck rack score is summed by multiplicity, matching the registered face-score ratio. If total rack score is zero, the fraction is zero. Cache exact stuck/total score pairs by state key within the search call, capped at 65,536 entries; after the cap, compute uncached.
- During greedy completion, apply the registered conservation adjustment only to root-player plays and pass when the opponent stuck fraction is positive. Leave opponent greedy choices, legal action scores, alpha-beta terminal utility, and actual game rules unchanged. Do not add MAGPIE build-chain or move-ordering mechanisms.
- Correctness tests: exact zero/partial/full stuck fractions including blanks and duplicate faces; exact penalty arithmetic and zero-fraction parity; deterministic no-stuck leaf action/value parity with the old evaluator; legal moves, rack/tile conservation, terminal score calculation, cache/uncached parity, and interruption preserving a legal completed-depth action. Rebuild release extension and run focused native/Python tests before the frozen cohort.

## Fresh diagnostic cohort and measurements

- Capture exactly eight eligible legal bag-empty states from local seeds 8220101-8220120 using the registered M816/M821 Greedy depletion method, with combined rack total 7-10. Capture cap 300 seconds; no seed-range expansion. M816/M819/M821 states and all M820-retired seeds are excluded.
- Control: width24, conservation off. Treatment: width24, conservation on. Both one worker, same SearchAgent seed per pair, same candidate pool and 6,000ms cap; alternate arm order.
- Obtain one local pinned Macondo v0.13.9 `SIMMING_BOT` action reference per state (15s decision timeout, 20s outer timeout). This is a policy reference, not an exact oracle, compute-matched comparison, game, or strength result.
- Record every action, legality/tile invariant, reference agreement, decision wall/CPU, completed depth, node count, fallback, Macondo wall, and seed provenance. Require eight eligible states and complete legal results in every arm. Any capture, helper, arm, or integrity failure retires the cohort; no retries or replacements.
- Directional diagnostic passes only if treatment gains >=1/8 reference agreements, median completed depth is no lower, and treatment fallbacks are no higher. Report per-position CPU/wall regardless of pass. No p-value or strength inference; no tuning on this cohort.

## Resources, licensing, and promotion boundary

Local Windows only; at most 20 local captures/300s, 16 Mitsake decisions x 6s, 8 Macondo decisions x 20s, and 600s total runner deadline. No Colab, data transfer, official seed, full-game match, champion/default change, or promotion. Record pinned source URLs/commit, GPL provenance, and the independent reimplementation boundary in the disposition. If the runtime or correctness gates fail, stop before reference evaluation and classify the failure.

This local diagnostic cannot clear the M796 full-panel host restriction or the M815 NWL23 cloud-rights boundary. Any full-game competitive test needs a separately registered protocol after the applicable execution environment is resolved.

## Reproduction

From `mitsake/`, run `scripts/m822_conservation_leaf_screen.py --preflight`, then once without `--preflight`. The runner must refuse overwrite and write capture, implementation freeze, progress, result, and hash manifest under `AI_Vault/external_runs/M822/`.

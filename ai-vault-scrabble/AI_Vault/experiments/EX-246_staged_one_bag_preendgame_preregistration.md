# EX-246 preregistration: staged one-bag pre-endgame search

## Hypothesis and primary intervention

At the one-tile-in-bag phase, exact enumeration removes tile-sampling variance but the current evaluator still stops after a shallow max-score reply. A bounded known-rack continuation on the leading candidates should improve late-game choices by distinguishing draws that lead to win, draw, or loss under actual endgame tactics.

The sole treatment package is `search_depth2_peg1_preendgame=true`: retain existing exact eight-world stage-zero depth-2 evaluation, then refine the four highest-ranked candidates using all physical one-bag worlds and a fixed three-ply known-rack endgame search followed by deterministic greedy completion. Candidate width, horizon, world weights, and fallback behavior are frozen here. The package is default-off. This is an integrated multi-stage intervention; individual components are not isolated because the candidate screen and deeper refinement form one search policy.

## Frozen exploration court

- Rust depth 2; **6,000 ms per decision** hard cap, including stage zero, refinement, and fallback.
- 12 root candidates, 64 requested stage-zero trials, `equity_score_union`.
- Uniform hidden-tile prior; exact physical-copy weights across all eight possible bag draws.
- Stage zero uses existing depth-2 rollout semantics. Stage one considers only the top four candidates by completed stage-zero mean.
- Stage one uses three plies of known-rack alpha-beta minimax. The state is fully known once the final bag tile is assigned. At the fixed horizon, finish by deterministic max-score greedy play to terminal and evaluate settled final spread from the root player's perspective.
- A candidate may enter the final comparison only if all eight world continuations complete. If any finalist is incomplete at the cap, abort stage one and choose from completed stage-zero values; never aggregate a partial world subset.
- Preserve the existing score-sacrifice guard. No global endgame threshold changes, posterior, win-probability conversion, or unrelated optional search flags.
- Matched control: same 6,000 ms court, depth-2 12 candidates / 64 requested trials, no PEG stage.
- Official EX-182 promotion court remains unchanged at 1,200 ms, depth 2, 12 candidates, eight trials, `equity_score_union`, and the frozen options. EX-246 cannot clear rung 13.

## Fresh registered panels

Seed blocks were registered in `docs/plan/benchmark-seeds.md` before this preregistration and before implementation:

- Treatment screen: `20264626`–`20264630`, 5 games.
- Matched-control screen: `20264631`–`20264635`, 5 games.
- Treatment exploration confirm: `20264636`–`20264645`, 10 games if the screen is not crushed and fidelity gates pass.
- Matched-control exploration confirm: `20264646`–`20264655`, 10 games if eligible; the combined 20-game exploration confirm is capped at 4 hours.
- Treatment `macondo-hasty-cgp` guardrail: `20264656`–`20264660`, 5 games after substantive implementation and only if the core package merits continuation.

Use `SCRABBLE_ENGINE=rust`, `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`, and unbuffered panel output. Each five-game screen is capped at 2 hours. Partial panels are incomplete evidence and consume their seed blocks.

## Correctness and performance gates before panels

1. Full pytest before implementation; preserve all existing quality floors.
2. Exhaustively verify physical-copy weighting for duplicate tiles and blanks in the eight-world split.
3. Compare root apply, final refill, bag-empty transition, pass, go-out, six-zero termination, and settled scores against independent Python `Game.apply` witnesses.
4. Test bounded endgame search against exact solve on small rack positions where exact search completes; verify alpha-beta values, terminal values, deterministic greedy finish, and no board/rack/bag mutation leaks between worlds.
5. Test all-or-nothing finalist completion and decision-cap fallback. The fallback must never choose using a partial set of hidden worlds.
6. Release native build, focused Rust/Python tests, and post-change full pytest must pass before any panel.
7. Add diagnostics for eligible one-bag decisions, stage-zero ranks, finalists, completed worlds, exact terminal leaves, greedy horizon leaves, nodes, elapsed time, and cap fallback. A panel that never activates the treatment or lacks these diagnostics does not pass fidelity.

## Analysis and decision rules

- Report treatment and control mean spread with 95% CI, score rate, actual Mitsake per-decision time, cap hits, full/fallback trials, one-bag eligible decisions, PEG completions, nodes, terminal/horizon leaves, and panel/replay divergence.
- Five-game screens are discovery only. Stop if treatment is crushed (mean spread ≤ −40 or score rate ≤ 0.15) or a correctness/fidelity gate fails. If uncertainty remains and the mechanism actually activates with complete telemetry, continue to the registered exploration confirm within its 4-hour combined cap.
- Exploration confirm signal: treatment-minus-control mean spread at least +8 and 95% CI lower bound above 0. This motivates a locked promotion candidate; it does not clear rung 13.
- Formal rung 13 still requires a separate fresh-seed significant-win confirm on frozen EX-182: mean spread at least +8 and 95% CI lower bound above 0.
- Capture same-seed diagnostic timelines for completed screen games when the replay helper remains within the recorded memory/time budget. If a replay must be stopped, preserve completed records and report the limitation; panel JSON remains strength authority.

## Provenance and baseline

Mechanism study: Macondo v0.13.8 GPL source/docs (local pin `d69baf9`) and MAGPIE GPL-3.0 README. Mechanism and attribution only; no source, tables, or constants copied. The original Rust implementation will use Mitsake's game transitions and endgame code.

At preregistration, worktree is dirty at HEAD `24f491e`. No code for EX-246 has been changed yet; JSON `git_revision` will identify HEAD, and results must note the dirty implementation state.

## Amendment 1: treatment panel recovery (2026-11-01)

The original treatment screen completed all five games on `20264626`–`20264630` (console spreads +28, +28, −65, −70, +67), but `ex043_macondo_panel.py` failed in report assembly because `merge_external_scores` did not accept the new PEG flag. No panel JSON was written; these outcomes are diagnostic only, the five seeds are consumed, and they do not satisfy any screen gate. The registry reserves replacement treatment screen seeds `20264661`–`20264665` before this amendment. Re-run the same frozen treatment command on that replacement block after the report-merger schema test and full pytest pass. All other preregistered blocks and all decision gates remain unchanged.

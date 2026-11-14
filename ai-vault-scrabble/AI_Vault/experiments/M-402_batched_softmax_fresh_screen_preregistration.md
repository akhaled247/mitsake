# M-402 preregistration: batched normalized rack posterior fresh screen

## Hypothesis

M-314's public-only normalized tau=3 reply-choice posterior may improve Mitsake decisions, but EX-279's treatment used 13.65% more decision compute and could not advance. M-316 subsequently verified exact serial/batched posterior output parity and a 78.88% median isolated-update speedup. **H1:** using the already tested batched implementation brings the complete posterior treatment within +/-5% of uniform-control mean decision compute on fresh paired games, without a crushed result.

This tests an integration/performance mechanism and a small exploratory strength screen. It does not test a new posterior likelihood, establish general strength, or authorize promotion.

## Arms and frozen settings

- Control: Rust uniform opponent-rack sampling.
- Treatment: `observed_play_softmax_posterior`, 64 public-consistent rack particles, normalized tau=3 softmax over all legal plays, native batched likelihood (the current path has `batch_normalized_softmax=True`).
- Both: NWL23, `macondo-simming` / `SIMMING_BOT`, `cgp_bot`, 6,000ms end-to-end decision deadline with 250ms reserve, depth 2, 12 `equity_score_union` candidates, 48 trials, spread objective, max-score reply, legacy utility/transition, exact endgame threshold 6, uniform depth-2 allocation, and all remaining EX-279 settings unchanged.
- No parameter tuning, fallback edits, time-budget changes, opponent changes, or source changes during the screen.

## Cohort and procedure

Use fresh base seeds `20267100-20267104`, five games per arm, same seed and seat schedule, serial control then treatment. Freeze both exact panel commands/settings, source and native-extension hashes before execution. Use the verified `mitsake/.venv` interpreter and release extension. Set `MACONDO_CGP_BOT_TIMEOUT_SIM=1200` and `PYTHONUNBUFFERED=1`. Apply a two-hour per-panel cap; no retries or replacements. Preserve full public turn traces and panel artifacts. Run M-310 independently on each panel/trace and require all five games valid, zero exclusions/privacy violations, correct opponent identity, and unseen-multiset checks before comparing.

Correctness precondition: rerun focused normalized-posterior and batch-equivalence tests, then verify the release native extension imports the batched symbol used by `SearchAgent`. Existing M-316 result (20 paired states, exact output match within 1e-12) is mechanism evidence, not a substitute for source/runtime verification.

## Endpoints and frozen advancement gate

Report treatment-minus-control paired spread per seed and mean with game-level interval, W-D-L/score rate, total Mitsake decision milliseconds including posterior inference, Macondo time, deadline overruns, cap-hit fraction, requested/completed rollout trials, posterior updates/ESS/fallbacks, elapsed wall time, and all audit results.

The five-game screen is eligible for the conditional exploration confirm only if both arms and M-310 audits pass, no games truncate, treatment mean spread is greater than -40 and score rate greater than 0.15, mean complete decision compute differs by no more than +/-5%, and correctness/release gates pass. No positive-spread requirement is added after seeing results; the frozen non-crushing and compute gates govern the screen. If any gate fails, retire the block and do not run confirm.

Conditional seeds reserved only for this protocol: paired 20-game confirm `20267105-20267124`; five-game `macondo-hasty-cgp` guardrail `20267125-20267129`. Run confirm and guardrail only if the screen is eligible, using the same frozen treatment, control, settings and decision compute gates. The 20-game confirm is exploratory and cannot clear rung 13. Any unused conditional block is retired, never recycled. If any panel or audit is invalid, stop; do not replace games.

## Falsification, contamination controls, and interpretation

The compute hypothesis is falsified if the batched path still exceeds the +/-5% difference. Practical benefit is not supported if treatment is crushed or the eligible 20-game confirm fails its preregistered advancement rules. Higher likelihood from M-314, M-316 kernel speed, or one positive five-game mean alone is not evidence of strength. Match seeds/seats, retain no panel outcome as an inference input, keep discovery/confirmation seeds separate, and preserve every failed artifact.

The resulting claim, if any, is limited to performance against the frozen NWL23 `macondo-simming` configuration. The champion, production default, and EX-182 promotion court remain unchanged.

## Provenance

This is a fresh replication of the EX-279 treatment after M-316 routed the exactly parity-tested batched implementation into `observed_play_softmax_posterior`. EX-279 used seeds `20266189-20266193`, had treatment-minus-control mean spread +24.2 with a broad interval, and failed compute matching at +13.65%; those outcomes are not reused for inference or tuning. See `M-402_paradigm_shift_notes.md`, M-314/M-316 findings, and the external-source links recorded there. No Macondo source is copied.

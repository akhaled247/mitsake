# EX043 replay and bilateral-clock feasibility closeout

**Disposition: INTEGRITY STOP / INVOKED_RETIRED / NO INFERENCE.** The two games
completed and their turns replayed, but the frozen requirement for positive
Macondo BestPlay time on every decision failed. Do not reuse seed `20301516` or
infer strength/fairness from this cluster.

## Integrity and replay results

- Seat-swap pairing: **2/2** complete NWL23 games, shared seed `20301516`, search
  seats 0 and 1, both end reason `playout`, neither truncated. Search lost by
  65 and 35 points; these two outcomes are descriptive only.
- Turn JSONL: **47** turns (game 0: 26; game 1: 21), contiguous indices.
  Mitsake actions were reconstructed from each exact public pre-move view and
  all passed legal move validation. Macondo had one legal candidate per turn,
  **0** illegal candidates, **0** fallback, and empty context errors.
- Bilateral charged `agent.choose()` wall from turn events: Mitsake
  **4322.567 ms**, Macondo **2089.377 ms**. Per-game totals are in replay
  selection JSON. Mitsake full-decision wall was **4322.320 ms**; algorithm
  elapsed **4319.912 ms**. The separate native-call clock was **0** throughout
  this default Python path and is not substituted for full-decision time.
- Macondo emitted **24/24** BestPlay metrics, totaling **43.0991 ms**, but
  **5/24** raw helper values were exactly **0 ns**. All had empty context errors
  and legal moves. The source timer is around `tp.BestPlay(ctx)` using
  `time.Since(...).Nanoseconds()`; the compiled helper reports Go **1.27.2
  windows/amd64**. This matches the already recorded M-984 finding: Windows Go
  `runtime.nanotime1` uses 100 ns `_INTERRUPT_TIME` ticks and returned zero for
  99,999/100,000 tight-loop intervals. M-985 prospectively defined zero as a
  censored interval `[0,100 ns)` and positive readings as
  `[max(0,d-100 ns), d+100 ns)`. This run's frozen preregistration required
  positive per-decision readings, so its clock criterion fails; do not
  retroactively apply M-985 or substitute helper outer wall.
- Replay consumer produced **2** ordinary positions and **5** clock-heavy
  positions from the losing games, ranked on full-decision wall. It labels
  move-error analysis `not_assessed`; long decisions are not called errors.
  Recursive hidden-state check passed on the sanitized output. Internal helper
  clock validity is explicitly `false` there.

## Artifacts and implementation

Panel, turn JSONL, replay selection, stdout/stderr, and launch metadata are
`EX043_replay_cluster_20301516_*`. Seedless helper preflight passed with the
original Macondo v0.13.8 repository helper; its opt-in metrics instrumentation
is in `mitsake/cmd/macondo-cgp-bot/main.go`. `go test ./...` passed for that
module; focused Mitsake tests passed **22/22**. The post-run consumer and event
clock reconciliation are tested. The compiled helper hash is recorded in the
preregistration and launch metadata.

No deeper local-reference comparison was run: this cluster failed its frozen
clock-integrity criterion. Do not launch another game until a new prospective
seedless clock protocol verifies the current helper runtime/quantum over fast,
endgame, pass, and play positions, retains raw readings as censored intervals,
and establishes a positive aggregate lower bound. Combine that check with
decision-reference work on eligible development traces and fresh independent
hidden worlds; keep clock-heavy positions distinct from moves judged errors.
M1038 remains reserved and untouched; failed seeds `20301515` and `20301516`
remain retired. See prior clock evidence `M-984_clock_validation_stop.md` and
`M-985_censored_bestplay_wall_preregistration.md`.

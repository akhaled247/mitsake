# EX043 replay and bilateral clock feasibility smoke

Status: **INTEGRITY STOP / INVOKED_RETIRED / NO INFERENCE**. One game started;
the default sibling CGP helper emitted no `METRICS_JSON`, so the second turn
failed closed. Do not retry or reuse seed `20301515`. See
`EX043_replay_instrumentation_smoke_closeout.md`.

## Question and fixed configuration

Can EX043 produce two completed, adjacent seat-swapped NWL23 Macondo v0.13.8
games with replayable Mitsake pre-move legal views, charged decision wall for
both actors, Mitsake internal search timing, Macondo helper BestPlay timing,
and explicit fallback/error provenance?

- One seat-swap cluster, games 2, base seed `20301515`.
- Opponent `macondo-hasty-cgp` using the existing v0.13.8-lineage CGP helper;
  Macondo shell `.tools/macondo-v0.13.8/macondo.exe`.
- NWL23, default EX043 Mitsake search settings, one search worker, no treatment
  flags. Adjacent games share the seed and reverse the Mitsake seat.
- Runtime pins: Macondo shell SHA256
  `19EBB9088898D76BB34FA419949620E3C6AE23C718FCA008905F46B8E3435330`;
  CGP helper SHA256
  `12CD2A02B00BF1372961A02BC90D892067E7578341176C02B9BD7AE0CCB83283`;
  helper Go build metadata links `github.com/domino14/macondo v0.13.8`.
- Keep panel JSON, turn JSONL, consumer output, stdout/stderr, and source/runtime
  hashes under this experiment's artifact prefix.

## Integrity criteria, frozen before invocation

Pass feasibility only if both games finish with valid terminal reasons and no
truncation; turn indices are contiguous and reconcile to the game's actor-clock
series; both actors have a finite nonnegative charged decision-wall entry for
each turn; every Mitsake decision has finite full-decision, native-search-call,
and algorithm elapsed time; every Macondo decision emits a finite nonnegative
internal BestPlay duration with empty context error; and the replay consumer
validates each captured Mitsake public view and observed action without hidden
or post-move state in emitted records. Any timeout, missing metric, context
error, invalid action/view, or incomplete game is an integrity stop. Do not
retry or reuse the seed after invocation. No win-rate, spread, or fairness
claim is authorized by this smoke.

## Analysis

Run the EX043 replay-position consumer on complete games. It selects the median
charged-wall Mitsake decision from each game and up to five highest native-search
clock decisions only from games Mitsake loses by final score. These labels are
descriptive diagnostics, not causal attributions. Record helper BestPlay time
separately from charged Macondo decision wall (which includes process/protocol
overhead).

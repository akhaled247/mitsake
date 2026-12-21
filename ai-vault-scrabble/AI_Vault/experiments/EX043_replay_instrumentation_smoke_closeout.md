# EX043 replay and clock feasibility smoke closeout

**Disposition: INTEGRITY STOP / INVOKED_RETIRED / NO INFERENCE.** Seed
`20301515` was invoked once and must not be reused. The preregistered two-game
seat-swap pair did not complete, and no spread, win/draw, or fairness claim is
available.

## Observed evidence

- Macondo shell: `.tools/macondo-v0.13.8/macondo.exe`, SHA256
  `19EBB9088898D76BB34FA419949620E3C6AE23C718FCA008905F46B8E3435330`.
- EX043 resolved the default sibling helper `.tools/macondo-cgp-bot.exe`, SHA256
  `12CD2A02B00BF1372961A02BC90D892067E7578341176C02B9BD7AE0CCB83283`.
  Its Go metadata names `github.com/scrabble-ai/macondo-cgp-bot` and Macondo
  v0.13.8, but a read-only binary string check found no `METRICS_JSON` or
  `bestplay_elapsed_ns` strings. The installed metrics-enabled v0.13.8-lineage
  bridge is `.tools/m972-bridge/macondo-cgp-bot.exe` (SHA256
  `BF19B0BDEA96FF22831C38C5BCE4B4FFE812C791FED9675ADCA096A2CA5BE591`); its
  source emits the required record. The smoke used the wrong helper for the
  frozen telemetry contract.
- Partial JSONL is preserved in `EX043_replay_smoke_20301515_turns.jsonl`.
  Search decision 0 completed with charged actor wall **1356.983 ms**. On
  opponent decision 1 the charged actor wall was **103.063 ms**, then
  `MacondoBestPlayTelemetryError: expected exactly one METRICS_JSON record on
  helper stdout`. No internal BestPlay time was emitted, no result JSON exists,
  and the seat-swapped second game never started. Combined process output is in
  `EX043_replay_smoke_20301515_panel.log`.

## Code and checks

EX043 JSONL now captures pre-move Mitsake public views automatically, charged
per-decision wall for both actors, internal Mitsake clocks, optional emitted
Macondo BestPlay time, and fallback/error fields. The consumer validates
complete-game turn coverage, actor clock series, public-view schema and
conservation, and observed play legality before selecting ordinary and costly
search-loss positions. Macondo decision failures now carry timeout/error
provenance; the smoke's original failure row predated that follow-up correction.

Focused checks: **22 passed** across replay selection, public-view capture,
Macondo BestPlay timing/failure provenance, and the existing M996 panel tests.
The consumer cannot analyze this partial run because the required complete
panel result is absent, as intended.

## Seedless preflight follow-up

The first alternate bridge check used `.tools/m972-bridge/macondo-cgp-bot.exe`,
but that binary is M-972-specific and rejects HASTY (`requires FAST_ML_BOT`).
The original `mitsake/cmd/macondo-cgp-bot` source is pinned to Macondo v0.13.8
and accepts HASTY. It now emits the exact metrics record only when
`MACONDO_BOT_BESTPLAY_METRICS_JSON=1`; default stdout behavior is unchanged.
`go test ./...` passed, and the isolated binary
`.tools/macondo-cgp-bot-metrics.exe` passed the exact EX043 resolver/env
preflight with a real positive BestPlay metric **2,011,300 ns**, empty context
error, one candidate, no fallback, and legal `8C STEARIN` (66 points). Helper
outer wall was **209.261 ms**, recorded separately. Full evidence:
`EX043_replay_preflight_20261213_original_helper.json`; the rejected M972
attempt is preserved in `EX043_replay_preflight_20261213.json`.

This preflight unblocks a new prospective seat-swap feasibility cluster on a
fresh seed, using the explicit original-source metrics binary. It does not
authorize a strength claim. Once complete games provide valid bilateral
clocks and replay views, use the costly-loss sample to choose the next engine
improvement and evaluate it on fresh matched seeds under registered criteria.
M1038 remains reserved and untouched.

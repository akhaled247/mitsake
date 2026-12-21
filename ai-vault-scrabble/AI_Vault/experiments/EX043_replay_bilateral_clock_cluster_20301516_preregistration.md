# EX043 replay and bilateral-clock feasibility cluster

Status: **INTEGRITY STOP / INVOKED_RETIRED / NO INFERENCE**. Both games and
replay selection completed, but 5/24 emitted Macondo BestPlay readings were
zero ns, violating the frozen positive-clock criterion. See
`EX043_replay_bilateral_clock_cluster_20301516_closeout.md`.

## Frozen configuration

- Fresh base seed `20301516`, one seat-swap cluster, two adjacent games.
- Pinned Macondo shell `.tools/macondo-v0.13.8/macondo.exe`, SHA256
  `19EBB9088898D76BB34FA419949620E3C6AE23C718FCA008905F46B8E3435330`.
- Pinned repository-source helper `.tools/macondo-cgp-bot-metrics.exe`, SHA256
  `4CC6D4F4F0A639FDB8674C9DDDC3CD363B4A14A5A15119B9BF4982AC050B9C42`, built
  from `mitsake/cmd/macondo-cgp-bot` with Macondo v0.13.8 dependency. Set
  `MACONDO_CGP_BOT_EXE` explicitly to this path. Resolver/env preflight evidence
  `EX043_replay_preflight_20261213_original_helper.json` passed with one
  positive real BestPlay metric and a legal move.
- Opponent `macondo-hasty-cgp` / `HASTY_BOT`; NWL23; default EX043 Mitsake
  settings; one default search worker; no treatment flags. Seat assignment
  reverses across the two games on the shared seed.
- Durable output prefix `EX043_replay_cluster_20301516_` for panel JSON, turn
  JSONL, sanitized replay selection, launcher metadata, stdout, and stderr.

## Frozen integrity criteria

Pass only if both games complete with terminal rule outcomes and no truncation;
game indices, seed pairing, opposite search seats, and turn indices reconcile;
each actor has a finite nonnegative charged decision-wall entry for every turn;
each Mitsake turn has finite full-decision, native-search-call, and algorithm
clocks plus a replayable legal action from its exact pre-move public view; each
Macondo turn completes with one positive BestPlay metric, empty context error,
zero illegal candidates, and no fallback; the consumer selects ordinary and
costly-loss positions from complete games; and neither raw telemetry nor
sanitized replay output contains hidden rack or ordered-bag data. Any failure
is an integrity stop; never retry or reuse this seed.

Macondo helper BestPlay duration is its own internal timer. Charged Macondo
decision wall includes helper startup, IPC, and parsing. Report both clocks and
their summed game totals separately. This two-game feasibility cluster cannot
support W/D/L, spread-strength, or fairness claims.

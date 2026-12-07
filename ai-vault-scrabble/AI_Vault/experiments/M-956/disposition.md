# M-956 stopped in the control arm on a missing Macondo NWL23 data file

## Status

`RETIRED_STOP`. No outcome analysis. No strength or runtime comparison is valid. Champion and defaults are unchanged.

## Integrity before the stop

`progress.jsonl` records `status=INTEGRITY_PASS` and `integrity_only=true` for seeds **20298271–20298276**. Those six clusters are not a completed comparative panel.

## Stop at seed 20298277

The seventh cluster stopped in the **independent_sampling** control arm before the **transpose_orbit_support** treatment arm ran. `progress.jsonl` records `status=INTEGRITY_STOP`, `integrity_only=true`, `integrity_pass=false` on the control arm only, and no treatment-arm object.

`data/20298277/independent_sampling/process_record.json` records `return_code=1`, `timed_out=false`.

`data/20298277/independent_sampling/stderr.log` shows the Macondo subprocess exiting because it could not find lexicon data file **NWL23.kwg**. The same stderr also reports:

- no config file found (`config` not found under `/home/agent/.config/macondo`; falling back to environment variables)
- `error-checking-for-datapath` (`stat : no such file or directory`)

The launcher then raised `RuntimeError` from `macondo_bot_play` after that subprocess exit.

## Reservation

`M-956_seed_reservation.json` is `RETIRED_STOP` with `stop_reason` “first runtime or integrity failure”. Invoked seeds are 20298271–20298277. Uninvoked seeds **20298278–20298310** are retired. `outcome_analysis_performed` is false. `valid_clusters` is 6 (integrity-pass count only; not an analyzed result set).

## Preflight gap

`preflight.json` has `preflight_pass=true` and `games_invoked=0`. It records NWL23 word count, matching arm binary hashes, freeze SHA-256, and a seedless symmetry/state-transition/fixed-world/equal-work pilot. It does **not** validate Macondo lexicon or datapath availability.

A later screen preflight must include a **seedless** Macondo NWL23 availability check (config/datapath and that the helper can resolve NWL23 lexicon data). Do not transfer restricted lexicon data.

## Code-level diagnosis

The M956 launcher sets `MACONDO_DIR` but does not set `MACONDO_DATA_PATH`. In Mitsake's pinned Macondo v0.13.9 configuration, the data directory is a separate `data-path` setting explicitly bound from `MACONDO_DATA_PATH`; setting `MACONDO_DIR` alone does not set it. The same omission is recorded in the earlier M503 failure, where the helper inherited the wrong data path. M956 repeated that configuration error. `mitsake/scripts/profile_rootwork_fixed_budget.py` already sets `MACONDO_DATA_PATH` to `<MACONDO_DIR>/data`; future panel launchers should follow that pattern and run a seedless helper check before reserving or invoking match seeds.

## What this does not support

Do not analyze spreads, walls, CPU, orbits, or moves from any M-956 cluster, including the six integrity-pass seeds and the incomplete 20298277 control start. M-956 is not evidence for or against transpose-orbit support.

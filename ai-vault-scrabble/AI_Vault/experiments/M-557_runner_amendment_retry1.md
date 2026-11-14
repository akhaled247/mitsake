# M557 retry1 amendment: six-second exact-tail budget

**Amended before retry1 evaluation, 2026-11-13.** Original M557 remains failed at its registered 2,000ms limit: 0/8 exact branches completed. It is not overwritten or pooled with this retry.

## Rationale

All eight native searches reached their 2,000ms internal bound after 31,017-71,338 nodes. Every transition was legal and all states had bag empty, 12 rack tiles, and valid board/tile invariants. This is a compute-limit result, not a fixture or legality failure. The project exploration policy allows up to 6,000ms per decision, so a single bounded retry at that cap distinguishes a too-small diagnostic budget from a tail search that remains infeasible at the full exploration allowance.

## Frozen retry procedure

- Use the same eight actual-rack branch states and ordering as M557; no branches may be substituted or removed.
- Increase only the native solver budget from 2,000ms to 6,000ms per branch. Keep `max_rack_tiles=12` and all other settings fixed.
- For every complete native result, run the independent Python solver with a 30-second subprocess wall limit. Require exact score and best-action parity.
- Stop after this retry. Do not run a larger budget based on observed values.
- Freeze the amendment, retry runner, unchanged M557 runner, prior failed raw output, and solver/native inputs before execution; verify all hashes afterward.

## Gate

Pass only if all 8 native branches complete within 6,000ms and all 8 Python results complete within 30 seconds with score/action parity. Otherwise classify as infeasible under the available exploration clock and do not build the sequence-form strength candidate from these exact leaves. No strength, default, champion, or promotion inference.

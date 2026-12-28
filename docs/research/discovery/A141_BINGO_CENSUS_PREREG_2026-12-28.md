# A141 bingo opportunity cost: preregistration

**Tree node:** A141 (parent E04), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A141 census outcomes.

## Census and decision trigger (frozen)

Fresh 1000 static-equity self-play prefixes `9630200001-9630201000`;
preselect actor seat uniform `{0,1}` and 1-based own turn uniform `{2..7}`
via stream `9630009001+index`; play to that turn. Opportunity = reached,
bag>=20, at least one legal bingo (7-tile play in `native_list_plays`), and
at least two guard-feasible top-six support actions. If fewer than 20
opportunities exist, close as opportunity-infeasible without an
incremental-value test; if >=20, calibration/incremental-error and spread
follow-up on disjoint worlds is required (not run unless triggered). No
retuning, expansion, integration, or default change.

Seed band exact-boundary checked before prereg: census
`9630200001-9630201000`; preselection `9630009001`.

# M670 disposition: timeout/oracle overlap infeasible

**Status:** disposed under the preregistered feasibility stop. No held-out labels were opened.

**Primary family:** Search structure and endgame solving (substantive streak 1 after M669's Evaluation family). **Secondary family:** Evaluation/utility/value model (the frozen M669 ranker was the treatment). This experiment tested whether the registered timeout cases could be paired with complete exact references; it did not establish whether the fallback improves action quality.

## Registered question and result

M670 asked whether a frozen M669 symbolic ranker could reduce exact action regret when a bounded bag-empty solve at 1,200 ms returned no completed root action. The comparison required at least 25 development and 25 held-out game groups where both arms timed out without a root incumbent and an independent exact root reference completed within 60 seconds. The 7-10 combined-rack-tile scope, clock, oracle cap, minimum support, and seed block were fixed before collection.

The frozen development split contained 87 positions. Both arms timed out without a root incumbent on 34 positions, showing the fallback regime is reachable in this cohort. The independent exact root completed within 60 seconds on only 11 of those positions. This is below the required 25 development groups, so the feasibility gate failed. Held-out positions were generated and hash-frozen, but no held-out exact values or labels were computed or read. There is no treatment-versus-control regret estimate and no strength inference.

The label run completed in 3,026.58 seconds, within the registered 7,200-second cap. The first five seed-ordered development root references yielded three Python/native exact-value matches and two Python-oracle timeouts; no mismatch occurred. These crosschecks do not change the insufficient-overlap result. The development labels hash is `92c1fd4d60dea8a9cd9496c85d50cf8fb2e2bd7bfda8cea04fbb96f6e947972b`; the development position hash is `5cc2255be6d3158ca6f40194c18396f10763ca744104fc6af774b2233b2a89b`. The held-out position hash remains `0b7517adf8fdb9e265c64d63c4ffe8e6984f8168ce657019c7ebcfcc86dcc806` and its outcomes remain unopened.

## Interpretation

The registered practical feasibility hypothesis failed for this cohort and exact-reference budget. The data distinguish two causes: no-incumbent timeouts occurred often enough (34/87), but exact-reference completion overlapped with only 11/34. The symbolic fallback's comparative value remains untested. Do not widen rack limits, increase the oracle cap, add seeds, or inspect held-out outcomes to rescue this experiment. Do not replay the development comparison as a strength or policy claim.

The opt-in Rust fallback and diagnostic binding remain test-only. Existing exact results and production defaults are unchanged; no champion, Macondo ladder, or EX-182 inference follows.

## Artifacts and reproduction

- Preregistration: `M-670_bounded_endgame_fallback_preregistration.md`
- Seed reservation and cohort integrity: `M-670_seed_reservation.md`, `M-670_data/cohort_freeze.json`
- Frozen source list: `M-670_source_freeze.json`
- Development labels and manifest: `M-670_data/development_labels.json`, `M-670_data/development_label_manifest.json`
- Per-row progress: `M-670_data/development_label_progress.jsonl`
- Held-out states only: `M-670_data/heldout_positions.json`
- Candidate and collector: `mitsake/scripts/m670_collect.py`; diagnostic implementation is identified by the source freeze.

From `mitsake/`, the exact feasibility labels were produced with:

```powershell
python scripts/m670_collect.py label-development
```

Do not rerun the one-shot label stage. `freeze-development` was not run because its registered >=25 gate cannot pass. `label-heldout` and `score` were not run. M670 is closed; unchanged reruns and criterion relaxations are prohibited. Next, record a fresh three-family slate before selecting a new substantive hypothesis.

# E04 early/midgame bingo-access residual: 160-cluster matched-5s Macondo panel (gate failed, closed)

**Stage:** mechanism development / exploration. Fresh local nonofficial seeds
only; no official seeds, default change, promotion, or strength claim.
Predeclared in `docs/research/discovery/E04_BINGO_ACCESS_PREREG_2026-12-28.md`.

## Mechanism frozen before outcomes

Opt-in default-off `SearchAgent(bingo_access_residual=True)` /
`--search-bingo-access-residual` on the unchanged champion depth-1 court
(top-six equity shortlist, trials 4, max_score opponent reply, legacy root
utility, original score-sacrifice guard, exact endgame; active only at
bag>=20 and opponent rack > 0). For each candidate play it forms the seven-tile
next rack as leave + sampled refill draw, using pre-choice unseen, 4 common
sampled opponent max-score reply worlds, and 8 common draw orders per world
(32 draw samples/candidate, each draw counted once). Access is whether the
rack has a legal seven-placed bingo on the surviving board with main word
length 7 or 8; prior is whether the rack can form any seven-letter lexicon word
ignoring the board. Bonus = fixed 50.0 points times the paired mean
`access - prior` probability difference added to the native rollout mean; no
raw next score is added and the KLV leave rebate is untouched. Original guard
reapplied; deadline abort (<160 ms remaining or native budget
remaining-120 ms) returns the native move with fallback logged. Live telemetry
records eligible/active/fallback, candidates, worlds, draws/samples, switches
vs native, non-equity-top selections, guard overrides, selected residual,
elapsed ms, and realized bingos.

Validation: 7 new focused tests (`test_rust_bingo_access_residual.py`, fresh
test seeds 1003000501-1003000506) and related suites passed **65/65**.
Pre-panel fresh static-opponent diagnostic (12 games, seeds 1003000701-0712):
95/95 active, 8/95 = 8.42% eligible switches (all-turn 5.41%), 0 fallbacks,
max overrun 0.0 ms, 20 realized bingos.

## Panel protocol and result

Protocol P, pinned `macondo-zig-auto` v1.0.8+NWL23 (`macondo-tf` SIU), 160
swapped-seat clusters on fresh collision-checked seeds `1004000001-1004000160`
(0 prior repo hits; 320 games per arm, 640 total), 40 chunks of 4 clusters.
Both arms used matched hard 5,000 ms total decision deadline and SIU movetime
with identical **100 ms preventive reserve** (effective 4,900 ms), cooperative
movegen deadline, warmup, seat-swap pairs, preserved racks. Predeclared
160-cluster 80%-power MDE at SD 0.44 = **0.0974 MP**. Live telemetry recorded
on every candidate decision.

| Metric | Control | Candidate | Paired delta (95% CI) |
|---|---:|---:|---:|
| Match points | 0.384375 | 0.3578125 | **-0.0265625** `[-0.06875, +0.0140625]` |
| Mean spread | -22.0969 | -24.6688 | **-2.571875** `[-9.478125, +4.35625]` |
| Search ms / pair | 1,986.99 | 6,750.10 | 3.4x |
| Decisions total | 3,832 | 3,832 | -- |
| Game wall s / arm (320 games) | 8,288.3 | 9,005.0 | -- |
| Max decision overrun ms | **0.0** | **0.0** | -- |
| Realized bingos | 536 | 535 | -- |
| Eligible/active decisions | -- | 2,543 / 2,539 | -- |
| Fallbacks | -- | 4 | -- |
| Switches vs native / eligible rate | -- | 218 / 8.586% | -- |
| All-turn switch coverage | -- | 218 / 3,832 = 5.689% | -- |
| Non-equity-top selections / guard overrides | -- | 600 / 946 | -- |
| Worlds / draws per world / draw samples | -- | 10,156 / 20,312 / 487,488 | -- |
| Nested bingo residual elapsed total | -- | 759,565 ms (~299 ms/active decision) | -- |

Cluster SD of delta MP **0.2654**, SE **0.02098**. All 160 clusters and all
640 games completed with 0 truncated games; control/candidate config differed
only in the intended flag (plus warmup timing), both reserve 100 ms.

## Gate outcome and disposition

- Delta MP `-0.02656` **< +0.02**: FAIL.
- Paired 95% CI lower `-0.06875` **not > 0**: FAIL.
- Mean spread delta `-2.572` **< 0**: FAIL.
- Eligible switch rate `8.59%` **>= 5%**: PASS.
- Clean clocks `max overrun 0.0 ms` (both arms): PASS.
- All clusters valid / config parity: PASS.

**Gate FAILED** on all three strength/spread criteria. The bingo-access
residual changed 8.6% of eligible decisions (218) but did not increase realized
bingos (535 vs 536) and was slightly negative on full-game MP/spread. Route is
**CLOSED for external advancement**; code/tests remain opt-in/default-off. No
model or threshold tuning, no seed reuse/replay, no official seeds, no
promotion, no default change.

Artifacts: `docs/research/discovery/E04_BINGO_ACCESS_PREREG_2026-12-28.md`,
`E04_BINGO_ACCESS_PANEL_160_2026-12-28.json`,
`mitsake/tests/test_rust_bingo_access_residual.py`,
`mitsake/scrabble_engine/agents.py`,
`mitsake/scrabble_native/src/search.rs`,
`mitsake/scrabble_native/src/movegen.rs`,
`docs/research/tools/early_rack_board_panel_dev.py`; raw panel output
`C:/Users/abdul/AppData/Local/Temp/opencode/e04_bingo_access_160`.

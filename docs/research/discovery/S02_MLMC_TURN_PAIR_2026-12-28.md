# S02 multilevel Monte Carlo over complete turn pairs: 160-cluster matched-5s Macondo panel (gate failed, closed)

**Stage:** mechanism development / exploration. Fresh local nonofficial seeds
only; no official seeds, default change, promotion, or strength claim.
Predeclared in `docs/research/discovery/S02_MLMC_TURN_PAIR_PREREG_2026-12-28.md`.

## Mechanism frozen before outcomes

Opt-in default-off `SearchAgent(mlmc_turn_pair=True)` /
`--search-mlmc-turn-pair` on the unchanged champion depth-1 court, active only
at bag>=20 and opponent rack>0. For top-six candidates, native Rust computes a
common coherent public deal without replacement (opponent rack O + bag token
order) across actions from pre-choice unseen via deterministic SplitMix64
public stream (no root RNG consumption; no hidden-rack read). Level 1 (8
worlds): `V1 = score(a)-score(b1)+KLV(our_leave)-KLV(opp_leave_b1)` after
max-score opponent reply. Level 2 (first 2 matched worlds): continue same path
with our refill/opponent refill draws, our max static-equity move c, opponent
max-score reply d2; `V2 = score(a)-score(b1)+score(c)-score(d2)+KLV(our_leave_c)-KLV(opp_leave_d2)`.
MLMC value = `mean_8(V1) + mean_2(V2-V1)`; leave differential appears once at
each horizon and telescopes. Our continuation policy is max static equity;
opponent is max score; both actor-local. Original score-sacrifice guard kept;
complete-batch fallback returns native move if remaining budget <300ms or
native budget remaining-150ms exhausts.

Validation: 6 new focused tests (`test_rust_mlmc_turn_pair.py`, fresh seeds
1005000301-305) cover default-off/validation, active telemetry/determinism/
clock, telescoping identity (`N1=N2` equals paired V2; formula exact), complete
batch fallback, bag<20 parity, and guard preservation; 71/71 focused+related
tests passed. Pre-panel fresh static-opponent diagnostic (12 games seeds
1005000201-212): 102 eligible/101 active, 29 changed=28.71% eligible switches,
1 fallback, 0.0ms max overrun, level1 11.6s/level2 6.6s, 21 realized bingos.

## Panel protocol and result

Protocol P, pinned `macondo-zig-auto` v1.0.8+NWL23 (`macondo-tf` SIU),
160 swapped-seat clusters on fresh collision-checked seeds
`1006000001-1006000160` (0 prior repo hits; 320 games/arm, 640 total), 40
chunks of 4 clusters. Both arms used matched hard 5,000 ms decision deadline
and SIU movetime with identical 250 ms preventive reserve (effective 4,750 ms),
cooperative movegen deadline, warmup, seat-swap preserved racks. Predeclared
160-cluster 80%-power MDE at SD 0.44 = **0.0974 MP**.

| Metric | Control | Candidate | Paired delta (95% CI) |
|---|---:|---:|---:|
| Match points | 0.3671875 | 0.3625 | **-0.0046875** `[-0.065625, +0.05625]` |
| Mean spread | -16.8406 | -21.4063 | **-4.565625** `[-14.6125, +5.396875]` |
| Search ms / pair | 1,994.68 | 5,766.99 | 2.89x |
| Decisions total | 3,857 | 3,799 | -- |
| Game wall s / arm (320 games) | 8,536.1 | 8,975.8 | -- |
| Max decision overrun ms | **0.0** | **0.0** | -- |
| Realized bingos | 560 | 569 | -- |
| Eligible / active | -- | 2,528 / 2,526 | -- |
| Fallbacks | -- | 2 | -- |
| Switches vs native / eligible | -- | 646 / **25.574%** | -- |
| All-turn switch coverage | -- | 646 / 3,799 = 17.004% | -- |
| Non-equity-top / guard overrides | -- | 494 / 1,145 | -- |
| Level1 worlds / level2 worlds | -- | 20,208 / 5,052 | -- |
| Level1 / level2 nested ms | -- | 364,582 / 205,923 | -- |
| Total MLMC elapsed ms | -- | 594,291 (~144ms L1, ~82ms L2 per active) | -- |

Cluster SD delta MP **0.3910**, SE **0.03091**; observed-SD MDE 0.0866 MP.
All 160 clusters/640 games valid, 0 truncated; config differed only in intended
flag (both reserve 250ms).

## Gate outcome and disposition

- Delta MP `-0.00469` **< +0.02**: FAIL.
- Paired 95% CI lower `-0.06563` **not > 0**: FAIL.
- Mean spread delta `-4.566` **< 0**: FAIL.
- Eligible switch rate `25.57%` **>= 10%**: PASS.
- Clean clocks `0.0 ms`, all clusters/config parity: PASS.

**Gate FAILED** on all strength/spread criteria. Route is **CLOSED for external
advancement**; code/tests remain opt-in/default-off. No tuning, seed reuse/
replay, official seeds, promotion, or default change.

## E04 refill clarification from source

Confirmed in `mitsake/scrabble_native/src/search.rs` (`bingo_access_residuals`):
after sampling opponent rack `O` from unseen, E04 sets
`residual_pool = subtract_counts(&available, opponent_rack)` and samples
refill tokens from that residual pool, so E04 refill draws excluded simulated
opponent rack tiles.

Artifacts: `docs/research/discovery/S02_MLMC_TURN_PAIR_PREREG_2026-12-28.md`,
`S02_MLMC_TURN_PAIR_PANEL_160_2026-12-28.json`,
`mitsake/tests/test_rust_mlmc_turn_pair.py`, native function in
`mitsake/scrabble_native/src/search.rs`; raw panel output
`C:/Users/abdul/AppData/Local/Temp/opencode/s02_mlmc_160`.

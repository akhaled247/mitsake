# A187 high scorer liquidity: preregistration

**Tree node:** A187 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A187 outcomes.

## Mechanism (frozen)

Heavy-tile liquidity valuation. Define heavy tiles as face value >=4
(`F,H,J,K,Q,V,W,X,Y,Z`). For a support play, count empty premium squares
(DL/TL/DW/TW) orthogonally adjacent to an occupied cell after the play
(existing board plus placements); liquidity = `min(1, anchors/12)`. Candidate
action value = `static_equity(action) + 0.15 * heavy_remaining_face_sum *
liquidity`, where heavy remaining face sum comes from tiles left after the
play. Control uses exact `equity`; native uses champion seeds
`1180500001-1180500060`.

60 fresh roots `1180200001-1180200240` (first60 valid; static prefix plies
3,5,7,9,11,13; bag>=20; >=2 guard-feasible support actions); evaluation worlds
16/root `1180400001+root*16+w`. Heavy conversion outcome on each eval world =
sum of face values of heavy nonblank tiles placed by the actor in the next 4
plies of deterministic static-equity continuation (two actor turns). Gate:
candidate mean heavy conversion > static control; candidate eval spread >
native champion with paired root-cluster bootstrap 95% CI lower>0 (seed
`1180600001`). Report heavy conversion, liquidity/remaining means, spread/MP,
switches, timing; if gates pass add default-off
`SearchAgent(a187_heavy_liquidity=True)` parity/clock tests; else close.

Seed bands exact-boundary checked before prereg: roots
`1180200001-1180200240`; eval `1180400001-1180400960`; native
`1180500001-1180500060`; bootstrap `1180600001`.

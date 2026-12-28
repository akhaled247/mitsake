# A188 S scarcity shadow price: preregistration

**Tree node:** A188 (parent ROOT), exclusive experiment-tree queue.
**Stage:** ROOT H local development only; default-off; fresh local nonofficial
seeds; no official blocks, promotion, defaults, or strength claim. Frozen
before A188 outcomes.

## Mechanism (frozen)

S-tile shadow price from finite hook access and unseen copies. After a support
play, `rack_s` = nonblank S tiles in original rack, `board_after_s` = visible
board S tiles plus placed nonblank S tiles, `unseen_s = max(0, 4 -
board_after_s - rack_s)`, `scarcity = 1 - min(1, unseen_s/4)`,
`hook_factor = min(1, hook_cells/20)` where hook_cells counts empty cells
orthogonally adjacent to occupied cells after the play. Let `s_left` be S
tiles remaining in leave. Candidate action value = `static_equity(action) +
3.0 * s_left * (0.5 + scarcity) * hook_factor`. Control uses exact `equity`;
native uses champion seeds `1190500001-1190500060`.

60 fresh roots `1190200001-1190200240` (first60 valid; static prefix plies
3,5,7,9,11,13; bag>=20; >=2 guard-feasible support actions); evaluation worlds
16/root `1190400001+root*16+w`. Net S use surplus outcome = sum of full static
move scores by the actor in the next 4 plies that place a nonblank S tile.
Gate: candidate mean S-use surplus > static control; candidate eval MP >
static control with paired root-cluster bootstrap 95% CI lower>0 (seed
`1190600001`). Report S use, hook/scarcity/leave means, spread/MP, switches,
timing; if gates pass add default-off
`SearchAgent(a188_s_shadow=True)` parity/clock tests; else close.

Seed bands exact-boundary checked before prereg: roots
`1190200001-1190200240`; eval `1190400001-1190400960`; native
`1190500001-1190500060`; bootstrap `1190600001`.

# M1460: independent confirmation of opponent-leave rollout utility vs Macondo

## Question and basis

M1451's 20-cluster screen found that opt-in
`rollout_utility="legacy_minus_opponent_leave"` (our score - opponent max-score
reply + our leave - opponent reply leave) scored candidate 14-0-26 vs control
11-0-29, paired MP delta +0.075 (95% CI [-0.075,+0.225]), mean spread delta
+9.900 ([-15.475,+34.825]), both audits passing. M1460 is a fresh independent
confirmation on a larger cohort and fresh seed block; no M1451 seeds or
outcomes are reused. M1450 remains an integrity-stopped retired route; M1452/
M1453 belong to another writer and are not reused or modified.

## Implementation and frozen inputs

The candidate uses the same M1451 implementation and explicit runtime
accelerator: `rollout_utility="legacy_minus_opponent_leave"` with
`mitsake/scrabble_engine/m1451_opponent_leave.py` using the control's native
`rank_search_candidates` comparator. M1451 preflight verified exact ranking
parity 20/20, patched/unpatched candidate 6/6, forced-Python legacy action and
RNG-state parity 10/10, six unit tests, and two isolated mutation probes; M1460
freezes the exact source explicitly, including the compiled native extension
and NWL23 KLV2 table (no blanket unrelated-script hashing).

## Arms and conditions

- Control: current champion defaults (Rust depth-1, six candidates x four
  trials, equity candidate pool, max_score reply, legacy rollout utility, exact
  endgame threshold 6, score-sacrifice guard on, cooperative movegen deadline,
  2,000 ms actor clock, 20 ms reserve, four workers each, uniform opponent rack
  model, no immediate-rackout or exchange override).
- Candidate: identical settings with only
  `--search-rollout-utility legacy_minus_opponent_leave`.
- Opponent: pinned local Macondo Zig v1.0.8 SIU `go auto`, NWL23/WESPA, four
  workers each, same pinned data/model and panel runner.
- Smoke seed `20304061`: one fresh seat-swapped cluster, two games per arm,
  blind legality/deal/config/KLV2/clock audit only.
- Main block `20304001-20304060`: 60 fresh NWL23/WESPA seat-swapped clusters,
  120 games per arm, 240 games total. Same block both arms; no outcome
  inspection between arms. Reserve rows before invocation; smoke retired after
  audits; main row `INVOKED_RETIRED` before control and `CONSUMED` only after
  both arms, both audits, and paired summary succeed.

## Audits, endpoints, confirmation gate

Prospective 2,100 ms per-decision ceiling. Both arms must pass independent
outcome-excluding legality, deal-parity, configuration (including
`search_rollout_utility`, `search_nwl23_klv2_loaded`, exact KLV2 SHA-256 and
champion-default extension flags), and clock audits before outcome analysis.
Report raw decision maxima and counts above 2,000/2,050/2,100 ms for both
engines, game-total times, W/D/L, and action-difference statistics.

Primary: paired seed-cluster match points (candidate minus control) across 60
clusters, 20,000 paired bootstrap resamples seed `14600101`. Secondary: mean
paired spread delta (seed `14600102`), W/D/L, SearchAgent/Macondo game-total
times, clock extremes, action differences.

Confirmation passes only if both audits pass, candidate-minus-control mean
paired MP delta is at least **+0.03**, its 95% bootstrap lower bound is
**> 0**, and mean paired spread delta is **> 0**. A pass can support a separate
scoped retention/promotion decision on fresh evidence; it does not itself
change champion defaults or authorize adoption. Failure closes this utility on
these seeds without retuning them.

## Integrity

No outcomes are read before audits. No hidden rack/bag order, future draw, or
restricted data is used. Source, compiled pyd, KLV2, lexicon, Macondo assets,
and preregistration are frozen before smoke. No post-result criterion changes,
no seed reuse, and no unrelated concurrent writer files are cleared or
reverted.


Pre-invocation seed note: an initial M1460 ledger append used 20303717-20303776 / 20303777 before freeze or smoke, but 20303717 was simultaneously claimed by concurrent M1454; those never-invoked rows were removed before freeze and the block moved to fresh 20304001-20304060 / smoke 20304061. No seed was invoked or reused.


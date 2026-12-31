# M1478: fresh conditional depth-2 proxy diagnostic (development only)

## Question and evidence

M1471 showed that applying depth-2 6x4 spread search everywhere is not
beneficial against Macondo go auto, while M1383's local terminal-proxy
screen reported a positive conditional result for depth-2 only when
`bag_count <= 14` or the acting player is trailing: MP delta +0.0125/root
(95% CI [-0.0025,+0.0325]), spread delta +2.3275 (CI [+0.145,+4.963]),
21/100 action changes, latency max 1,693.5 ms. M1383 failed its +0.02 MP
gate and its cohort is closed and not reused here. M1478 tests whether that
conditional policy replicates on a fresh independent cohort of recent public
games, before spending any official seed block.

## Frozen cohort and arms

- Source: archived public `public_view_before` records from the audited
  control arm of M1476 (champion defaults, pinned Macondo Zig v1.0.8 SIU
  `go auto`); no outcome, score-after, hidden rack, or hidden bag-order field
  is read. Select one eligible public Search decision per source game cluster
  and stratum using deterministic hash ordering and a max-flow assignment of
  100 distinct clusters, 25 each to `low_lead`, `low_trail`, `mid_lead`,
  `mid_trail` (low = bag 7-14, mid = bag 15-30; lead means actor margin >= 0).
  This reuses no M1383 roots.
- Control: champion depth-1 Rust 6x4 equity pool, `max_score` reply, legacy
  utility, exact endgame threshold 6, score-sacrifice guard on, 2,000 ms total
  decision deadline with 20 ms reserve, cooperative movegen deadline,
  null certification (no extra option).
- Conditional candidate: same configuration; depth-2 6x4 spread search with
  1,800 ms inner cap when `bag_count <= 14` or actor is trailing (`margin <
  0`), otherwise depth-1. This is a phase/score-gated depth-2 policy, not the
  all-game depth-2 package rejected by M1471.
- Engine seeds `147810000-147810099`; independent world seeds
  `147820000-147820399`; cluster bootstrap seed `14780123`; 4 paired
  static-equity terminal worlds per root. No official benchmark seed is
  reserved or invoked.

## Endpoint and gate (development only)

Recompute both actions before terminal evaluation; all actions must be legal
in the equity top-six support and all candidate decisions within p95 <=2,000
ms and max <=2,050 ms with 24 configured trials on baseline. Evaluate terminal
WS/MP differences by pairing both actions on the same four worlds per root,
finish with native static-equity rank-one continuation, and bootstrap over the
100 root clusters. Advance to a separately preregistered official panel only
if at least 10/100 actions differ, the clock gate passes, and mean MP delta is
positive with 95% cluster-bootstrap lower bound >0 (secondary spread delta
reported). Otherwise close this conditional depth-2 mechanism on this cohort
without retuning, default change, or seed reservation. No production source
change is part of M1478.

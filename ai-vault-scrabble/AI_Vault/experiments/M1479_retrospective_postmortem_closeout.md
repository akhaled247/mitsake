# M1479: retrospective postmortem of the 200 audited M1476 control games

**Status: DIAGNOSTIC CLOSED / NO NEW POLICY OR SEED ROUTE.** Descriptive
outcome-conditioned retrospective on the audited M1476 main control arm only
(champion defaults, Macondo Zig v1.0.8 SIU `go auto`); candidate arm and hidden
racks/order fields are not read. No strength inference, official seed
reservation, engine edit, or default change.

## Results

- W-D-L **86-1-113** (200 games); mean score Search 412.36 vs Macondo 426.08,
  mean spread -13.73. All 4,863 completed turn rows were present.
- Win/loss phase signature replicates M1464 (mean Search minus Macondo points
  per game; positive favors Search):

  | bag before | Win net | Loss net |
  | --- | ---: | ---: |
  | 31+ | +40.29 | -47.44 |
  | 15-30 | +19.92 | -11.95 |
  | 7-14 | +3.92 | -4.32 |
  | 1-6 | +26.64 | +8.03 |
  | 0 | -11.36 | -29.15 |

- Bingo counts (moves scoring >=50 per game): wins Search 2.80 vs Macondo
  1.86; losses Search 1.50 vs Macondo 2.88. This is the same early scoring /
  bingo-opportunity gap seen in M1464, not a missed-play signature.
- Native `max_play_score` regret on 2,401 Search play turns (play score from
  notation, so bag-0 rack-out bonuses are excluded): mean 2.74, median 0;
  >=5 on 523 turns, >=15 on 92; 18 missed 50+ plays out of 428 turns where one
  existed. Regret was 2.38 in wins vs 3.03 in losses; phase means were 2.62
  (31+), 2.64 (15-30), 3.05 (7-14), 3.48 (1-6), 2.71 (0).
- Turn kinds: Search made 0 exchanges and 21 passes (all at bag 0); Macondo
  made 14 exchanges and 46 passes. Low-max-score turns (native max-score <=20
  with bag >=7) occurred on 170/2,401 Search turns in 109/200 games (69 in wins,
  101 in losses).

## Disposition

M1479 confirms that the observed gap is concentrated in deal/opening phase
scoring and bingo opportunity and that raw max-score regret remains small; it
finds no new actionable decision-level weakness. The low-rack/zero-exchange
observation does not reopen a static exchange rule: EX-218
(`consider_exchanges`) was crushed (-85 mean spread over 5 games), and the old
depth-2 root-exchange route failed throughput and was removed. No new mechanism
meets the expected-effect/power bar for a fresh seed block. Plateau/resource
barrier remains as recorded in `docs/research/discovery/EVALUATOR_DECISION_2026-12-27.md`
and `SESSION_CHECKPOINT.md`.

Artifacts: `M1479_retrospective_postmortem.py`,
`M1479_postmortem.json` (script/output hashes and aggregates).

# M1482: local diagnostic of root-level exchange search

**Status: preregistered before execution; development-only; no official seeds.**

## Question and evidence

M1479 found Search played no exchanges in 200 audited M1476 control games
while Macondo exchanged 14 times; 170 Search turns had native max-play score
<=20 with bag >=7. The closed EX-218 static exchange rule exchanged too often
(-85 mean spread over 5 games), and the old depth-2 root-exchange benchmark
failed throughput. This diagnostic tests a distinct root-level mechanism:
offer the champion action plus top static-leave exchange candidates as root
actions, choose among them with paired terminal playouts on discovery worlds,
and evaluate the selected policy on independent holdout worlds.

## Cohort, candidates, split

- Fresh local NWL23/WESPA-double roots: 48 GreedyAgent 3-ply prefixes from
  local seeds `914802001-914802120` (no outcome read for selection).
- Champion action: default champion SearchAgent call at each root (6x4,
  depth-1 legacy, equity pool, max-score reply, guard on, 2,000 ms cap).
- Exchange candidates: up to three legal `generate_exchanges` actions ranked
  by descending kept-tile KLV2 leave value (ties by sorted exchange tuple).
  No static post-hoc exchange rule is used.
- Candidate set = champion action plus those exchange actions (deduplicated).
- Per root, four discovery worlds (`148220000 + root*8 + 0..3`) from the
  public unseen tile multiset: apply each candidate action in the same world
  and finish with the frozen M1378 static-equity rank-one continuation. Select
  the action with highest mean terminal match-point value (ties: higher mean
  spread, then earlier candidate order).
- Four independent holdout worlds (`148220000 + root*8 + 4..7`) evaluate
  selected action minus champion action with the same paired continuation.

## Endpoint and gate (development only)

Primary: mean held-out terminal MP delta (selected minus champion) over 48
roots with 20,000 root-cluster bootstrap resamples (seed 148200123).
Secondary: spread delta, selected-action counts, action-change count, and
selection/playout timing. Gate for considering a later native implementation
and fresh serious-opponent route: >=5/48 changed roots, holdout mean MP delta
>= +0.02 with 95% bootstrap CI lower bound >0. Failure closes this
root-level exchange diagnostic on this cohort without retuning, official seed
reservation, engine/default change, or strength claim. Local static-equity
continuation validity remains a documented limitation.

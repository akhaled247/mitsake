# Where paired games first depart

Exploration on 2026-12-27 UTC. The public comparison covers M1474 and
M1476 (SCI-ROOTS-01). A separate retrospective calculation concerns M1475.
The original results were known. No games, training, seed invocation,
new gate or strength inference.

## A late intervention can inherit an earlier difference

M1475 compared a bagless horizon policy with the guarded control. Its
[registered result](../../../ai-vault-scrabble/AI_Vault/experiments/M1475_results.md)
remains −4 match points across 120 paired games (−0.0333 per game).
In **nine of the ten games that changed winner**, the first observable
difference was a Macondo turn with tiles still in the bag. The treatment
was unavailable at that point.

| First public difference | Games | Deals touched | Gains | Losses | Total ΔMP | Total Δspread |
|---|---:|---:|---:|---:|---:|---:|
| Opponent before eligibility | 31 | 27 | 2 | 7 | −5 | −228 |
| Search at or after eligibility | 39 | 33 | 1 | 0 | +1 | +249 |
| Opponent after an identical Search choice at eligibility | 1 | 1 | 0 | 0 | 0 | +2 |
| Same moves with eligibility | 28 | 26 | 0 | 0 | 0 | 0 |
| Same moves without eligibility | 21 | 17 | 0 | 0 | 0 | 0 |

Each game contributes once. Both seats belong to one deal, so row deal
counts can overlap. Differences are candidate minus control. All **60**
paired deal deltas for both metrics agree with the source summary.
An independent pass grouping by game and seat, comparing play notation
and public move type, and computing scores from the terminal turn ledger
gave the same 31/89 partition and totals. There were no drawn games.

The first eligible decision is a Search turn with zero in the bag and
7–14 tiles across the racks. The branch at `mitsake/scrabble_engine/agents.py`
in the freeze `2fe69515` and panel revision `7743a5ca` agrees. Its Git blob
with CRLF reproduces the recorded source hash. Of 68 games with a common
eligible entry, 35 changed at entry and four first changed on a later
Search action. Of the 31 earlier mismatches, 29 control and 21 candidate
games eventually reached eligibility. **Their later results can still
include treatment effects.** Excluding them or promoting +1 as an estimate
would change the population. The cause of opponent variation is unknown.

For an endgame-only development probe, use one fixed prefix per game.
At the first eligible Search turn compare both policies from the same
public position, including margin, scoreless count, time left, solver
budget and any relevant policy state. At empty bag the unseen tiles are
determined from the board and the acting rack. Record both chosen actions,
proof status and W/D/L under a stated continuation. Allow further changes
after identical first actions if measuring the whole policy. Count
unreached games in the prevalence denominator and keep unresolved values
explicit. Perfect play and opponent-specific continuation answer different
questions. No claim about other panels follows without their own traces.

## How much of a paired log provides comparable decisions?

For each bag size group, count aligned turns up to and including the first
different action. S denotes Search and O the opponent. “First” counts
games whose first difference occurs on that actor's turn in the group.
Each row counts distinct deals with at least one such aligned turn.

| Panel | Bag | Deals | S turns | S first | O turns | O first |
|---|---|---:|---:|---:|---:|---:|
| M1474 | 31+ | 60 | 423 | 90 | 386 | 16 |
| | 15–30 | 14 | 21 | 5 | 19 | 3 |
| | 7–14 | 6 | 3 | 1 | 5 | 2 |
| | 1–6 | 3 | 3 | 1 | 2 | 0 |
| | 0 | 2 | 1 | 0 | 2 | 0 |
| M1476 | 31+ | 100 | 500 | 166 | 424 | 17 |
| | 15–30 | 17 | 27 | 3 | 29 | 0 |
| | 7–14 | 14 | 15 | 1 | 12 | 0 |
| | 1–6 | 13 | 12 | 4 | 8 | 0 |
| | 0 | 9 | 15 | 2 | 19 | 0 |

Search diverged first in 97/120 and 176/200 games. All 451 and 569
aligned Search views respectively matched exactly, including board,
acting rack, public unseen counts, bag count, scores, turn, opponent
rack size, scoreless count and settlement mode. Zero missing Search
views or unmatched prefixes in every phase. Opponent private views
are absent throughout by design. Two and seven games respectively
ended with no public difference. No game outcomes entered this index.
The independent notation-based pass reproduced both actor counts and
all equal games. In M1476, 28 of 60 changed Search openers were main
diagonal transposes. Counting these as independent strategic alternatives
would overstate the variety of opening choices. A tie breaker can still
be sensitive to orientation.

Equivalence compares the public fields in the records, excluding clock
state and internal randomness. Identical exchanges mean identical
observable action type. No exchanged identities were inferred. In M1474,
four paired games contained a common exchange and all later differed.
In M1476, eight contained a common exchange and seven later differed.
A matched view does not establish identical private histories. No
post-divergence turn is a matched root. These counts describe the
decisions that can be compared directly, without estimating legal
alternatives, utility or causal gain.

## Reproduction

From the repository root, using the [read-only calculator](tools/paired_prefix.py).

```powershell
mitsake\.venv\Scripts\python.exe -B docs\research\discovery\tools\paired_prefix.py
mitsake\.venv\Scripts\python.exe -B docs\research\discovery\tools\paired_prefix.py --horizon
```

The inputs are `ai-vault-scrabble/AI_Vault/experiments/<ID>_main_<arm>_{turns.jsonl,panel.json,audit.json}`
and, for the second mode, `M1475_summary.json`. Full hashes are checked
against each audit and printed. Control/candidate turn hash prefixes are
`6b737ed0ca5e` / `0504eea8e534` (M1474), `a873877470d9` / `14f99f86d3e3`
(M1475), and `08665397cb8d` / `be2c06212c30` (M1476). Group by original
game index, seat and zero-based turn. Pair on the original deal. Stop at
the first inequality of (move kind, board after) with matching input
fields. All original deals stay intact.

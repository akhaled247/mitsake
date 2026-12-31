# What prevents Search from leaving one tile in the bag?

**SCI-TEMPO-01 · Independent public audit · 27 December 2026**

On the released M1476 control, even choosing a leave-one play whenever
the six-candidate pool and score guard allow one reaches just 35/141
turns. Only 29/141 have one there that preserves or beats the recorded
raw score. Those include all 17 already taken. This leaves **12 additional
turns** for a selector change that preserves immediate points and obeys
both constraints. All counts describe the archived positions. Changing a
play changes later positions.

## Opportunity by starting bag size

Each cell after the first two columns counts Search turns with at least
one qualifying placement. The last column considers **all** legal plays
spending exactly bag size minus one and compares their best raw score
to the actual play. S is Search and O is Macondo Zig. No opponent hands
or counterfactual opponent eligibility were reconstructed.

| Bag | Left one S / O | Legal | Top six | Guard eligible | Eligible and no raw cost | All legal options cost ≥20 |
|---|---|---:|---:|---:|---:|---:|
| 2 | 2/36 · 9/20 | 36 | 8 | 4 | 3 | 9 |
| 3 | 3/24 · 24/32 | 24 | 18 | 8 | 6 | 4 |
| 4 | 6/27 · 16/34 | 27 | 22 | 13 | 11 | 5 |
| 5 | 5/30 · 9/24 | 29 | 13 | 8 | 8 | 8 |
| 6 | 1/24 · 9/24 | 19 | 4 | 2 | 1 | 1 |
| **Total** | **17/141 · 67/134** | **135** | **65** | **35** | **29** | **27** |

The opponent minus Search difference is 37.94 percentage points with
paired-deal SE 4.90. Within each of the 100 original two-seat deals,
center each side's events by its pooled rate times exposures, divide by
that side's total exposures, and difference the contributions. Sum their
squares, multiply by 100/99 and take the square root. Include zero-exposure
deals. No game result enters eligibility or rate estimation.

Among 135 legal opportunities, 86 require giving up raw points to leave
one even with unrestricted admission. In 27, the minimum sacrifice is at
least 20 points. A blanket leave-one rule has a large opportunity cost.
These data give no causal estimate of its strategic value.

## Independent checks

- Reconciled **4,863 turns, 200 games**. Newly occupied cells give tile
  expenditure. Refill into seven slots, bounded by the prior bag, exactly
  reproduces both public rack sizes and bag counts. An exchange is neutral
  for these totals. The spend and refill tests agree on all 275 exposures.
- Search emptied the bag in 153 games. Search went out in 42 of those and
  the opponent in 111. In the other 47 games Search went out 18 times,
  the opponent 28 and one game ended after six consecutive zeros. Thus
  emptying the bag does not determine which side goes out.
- Rescored every newly formed line, including crosses, premiums, blanks
  and seven-tile bonuses, from board changes alone. Raw points were
  81,925 S and 83,912 O. Playout awards were 556 S and 1,316 O. For the
  scoreless ending the ledger deductions were 10 S and 12 O. Their sum
  agrees with residual face value. The check uses total face value minus
  placed face value and never infers an opponent rack. Each final score
  reconciles with the archived panel.
- The Python generator enumerated 135,755 placements over 141 Search
  decisions. Recomputed equity from raw score and the local leave reader.
  The guard requires at least the static leader's raw score. Resolve
  top-six cutoff ties conservatively by bounding all choices consistent
  with the recorded placement. Lower and upper opportunity counts agree
  in all five strata. This independently reproduces the
  [original native opportunity counts](PLATEAU_2026-12-27.md) with a
  different generator. The current native binary differs from the old
  freeze and was not used to establish admission.

## Local reproduction

```powershell
mitsake\.venv\Scripts\python.exe -B docs\research\discovery\tools\tempo_ledger.py
```

The [calculator](tools/tempo_ledger.py) uses
[public archive checks](tools/paired_prefix.py), verifying the turns and
panel hashes against `M1476_main_control_audit.json`. Turns SHA-256 is
`08665397cb8db7c6b28c9b430225712526f3a77d41ce8ccdd42ab81ec31a63d4`.
It verifies the relevant Python sources and local asset hashes against
`M1476_source_freeze.json`. All archive paths are under
`ai-vault-scrabble/AI_Vault/experiments/`. No games or random draws.

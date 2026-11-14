# M452: Held-out confirmation of actor-aware exact root ordering

## Candidate and independent position set

M451 found that actor-favorable immediate-score-first root ordering preserved exact utility and returned legal moves on all nine M447 training positions, with a geometric-mean node ratio of .427. That result is development-only. M452 freezes that single treatment (`root_order=1`) and compares it with existing ordering (`root_order=0`) on all 19 eligible M450 positions from 13 fresh game groups. M450 had measured baseline complexity descriptors but did not evaluate or expose move choices; M451 did not inspect M450 positions or results.

## Procedure

- Before opening treatment results, verify the M450 public audit, collection manifests, and trace hashes. Use all positions from the M450 analysis artifact (bag empty, combined rack <=6, slate >=16); no selection by node count or other solver outcome.
- Reconstruct each position independently from its public state. For each position run a fresh baseline and treatment solve using the same rebuilt native extension, lexicon, transposition table initialization, and runtime. Root mode 0 is unchanged generator/history order; mode 1 sorts current root actions by immediate score favorable to the acting player (high first when maximizing, low first when minimizing). Internal ordering is identical.
- Measure exact nodes and wall time. Require every action legal and exact utility identical within each pair. Also require mode-0 nodes to match the archived M450 baseline on all rows; a mismatch invalidates the comparison.
- Primary statistic: geometric mean over the 19 per-position treatment/baseline node ratios. A useful improvement requires ratio <=0.85 and lower game-macro mean log-node ratio in at least 10 of 13 groups. All exact solves must complete within the 600-second total cap.
- No move regret, outcome, playing-strength, or M431 timeout claim. No threshold/order tuning or repeat on these positions. Champion and defaults remain frozen.

## Falsification

Fail the candidate on any correctness mismatch, archived baseline mismatch, timeout/cap breach, geometric-mean ratio >0.85, or fewer than ten improving groups. A pass licenses a later competitive-strength test at equal time budgets; it does not authorize production-default promotion by itself.

## Reproduction

Freeze the M452 analyzer, this protocol, M450 audit/manifests/traces and row-level analysis, current Rust source/extension, Python runtime, and lexicon. Then run:

```powershell
cd C:\GitHub\scrabble
mitsake\.venv\Scripts\python.exe mitsake\scripts\m452_heldout_root_ordering.py --preflight
mitsake\.venv\Scripts\python.exe mitsake\scripts\m452_heldout_root_ordering.py
```

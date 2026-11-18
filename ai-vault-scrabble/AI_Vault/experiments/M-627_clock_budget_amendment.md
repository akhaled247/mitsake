# M627 preregistration amendment: total decision clock

**Date:** 2026-11-14. **Applied before adapter implementation, smoke games, or match data.** This amendment supersedes only the 1-second clock wording in the initial M627 preregistration; seed block, opponent, metric, game count, seat pairing, and decision criteria stay fixed.

## Reason

Source/configuration review found that M595's 1,200 ms setting is a cap on depth-2 rollout work, not a cap on the whole Mitsake decision. Root candidate generation and supporting work sit outside that sub-budget. Quackle's Toronto strategy accepts an integer `secondsPerTurn`, so the originally proposed 1-second configuration could give Quackle a smaller complete-turn budget while implying equal compute. This is a protocol feasibility finding, not a result from M627 games.

## Amended clock

- Set an external total decision deadline of **2,000 ms** for both engines, measured from entry to the policy call through returned move.
- Quackle Toronto: `secondsPerTurn=2`, one thread, plus a 2,000 ms abort/deadline dispatch in the standalone harness where supported.
- Mitsake: preserve the M595 candidate pool, 96-trial allocation, 1,200 ms depth-2 rollout cap, and other frozen M595 settings; set `total_decision_deadline_ms=2000` and cooperative movegen deadline enforcement. Record if either deadline path is advisory or if the engine cannot return a legal fallback within the limit.
- Call this **M595 settings under a 2-second total decision envelope**, not an unchanged M595 run. The one-second experiment specification is superseded before data and remains in the original preregistration for audit history.
- The 14,400-second total panel wall cap remains. The study remains nonofficial, descriptive external-opponent characterization with no Macondo promotion effect.

## Gate and analysis unchanged

The panel still requires 20 seed pairs (20270673-20270692), two seat-swapped games per pair, 40 complete terminal games, legal move parity, exact NWL23 membership, and frozen input hashes. The 95% paired interval and support/falsification rules remain unchanged. Feasibility must demonstrate both total clocks and actual work distributions before the strength panel starts. If either engine has material unbounded overrun, stop before collection; do not adjust the clock after seeing match outcomes.

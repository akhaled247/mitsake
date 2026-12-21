# M-1036 source selection (2026-12-13)

## Context

M-1035 closed with 0/12 action change and fixed-work gate fail under **6000 ms** cap. M-1032 bootstrap diagnostic shows high root rank noise under fixed **12×64** work. Closed reply families: spread/threat/opp_leave/own_leave/counter_score top-4, phase-stream, allocators, exchange posterior.

## Selected

**`opp_bingo_threat_max_top4`** — on the simulated **opponent reply ply only**, enumerate top-**4** plays by immediate score; apply each reply; evaluate whether the opponent’s **post-reply rack** has any legal **seven-tile bingo** on the resulting board (`rack_has_legal_bingo`, same detector as EX-261 / `bingo_threat_extension`); **select the reply with maximum bingo threat** (tie → highest score). Own-response ply remains max-score. Distinct from M-1007 (our static-equity counter-min), M-1035 (counter score-min), and EX-261 depth-4 **extension** (no extra plies).

**Source:** EX-261 prereg hypothesis that bingo-lane structure on the board after opponent refill matters for tactical root choice; gap-matrix post-M916 note on board-risk / reply-value before widening roots; native `rack_has_legal_bingo` (legal pattern enumeration, not score proxy).

## Not selected

| Idea | Reason |
| --- | --- |
| `bingo_threat_extension` / EX-261 retune | crushed Macondo screen; closed |
| `lead_flip_extension` / EX-265 | closed confirm |
| `counter_search*` | EX-224 closed |
| `depth2_equity_gap_max` | EX-197 / legacy gap screens closed |
| `spread_min_top4` / M-1022 family retune | user exclusion |
| Allocators / near-score admission | M-1030–1032 closed |
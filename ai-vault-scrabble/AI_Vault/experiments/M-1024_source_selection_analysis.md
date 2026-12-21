# M-1024 source selection (2026-12-13)

After M-1023 `equity_charge` failed (0/12 action change), the next route must not retune **102310xxx** or repeat closed opponent top-4 reply policies (`spread_min`, `threat_min`, `opp_leave`).

**Selected:** `own_leave_max_top4` — own-response ply rack conditioning (max KLV leave among top-4 score plays). Symmetric scoring enumeration to M-1012 but on the **opposite ply** and **opposite leave extremum** (max own leave vs min opponent leave). Not tested in RESEARCH_LOG or vault M-10xx series.

**Not selected:** `counter_search*` (EX-224), `legal_state` transition-only retest (no new inner policy), `game_time_bank` (Macondo court), `board_bingo_stratified` (EX-234), trial rebalance (EX-199), partial CRN retune (M-1005 retained).
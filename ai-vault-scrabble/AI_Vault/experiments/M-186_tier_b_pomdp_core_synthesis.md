# M-186 — Tier B POMDP-core synthesis

**Phase:** `S-TIER-B-POMDP-CORE` **DONE** (2026-10-25)  
**Lead court:** **EX-182** unchanged for promotion.

## Engineering shipped

| Track | Outcome |
| --- | --- |
| **GADDAG** (M-187–M-188) | KWG/Gordon spike; crowded parity **PASS**; default wiring **NO-GO** |
| **Belief** (M-172–M-175) | `search_leave_weighted_rack_sample`; reply port **NO-GO** (M-173) |
| **PV** (M-176–M-177) | `search_depth2_pv_candidate_first` |
| **Endgame** (M-178–M-180) | Eligibility + oracle tests; late-game audit memo |

## Strength (5g SC-RUN vs `macondo-simming`)

| EX | Mean spread (95% CI) | Verdict |
| --- | --- | --- |
| **EX-200** (leave-weight 0.25) | **−5.0** (−70.5 to +60.5) | **Ambiguous**; best simming 5g in recent Tier B |
| **EX-201** (+ PV-first) | **−33.2** (−122.9 to +56.5) | **Ambiguous**; not promoted over EX-200 |

**Guard M-185** vs hasty: **+27.4** (−25.5 to +80.3) — no regression.

## Ladder

Rung 13 remains **BLOCKED** (`significant_win` not met on simming court).

## Next LOOP (owner)

1. Optional **EX-200 10g confirm** (mean > −40).  
2. Ladder confirm vs **calibration scale** vs further **clock-smart** work — owner pick.  
3. GADDAG default only with new prereg if profile warrants.

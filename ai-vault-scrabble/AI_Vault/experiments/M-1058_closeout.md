# M-1058 closeout — narrow-lead win-first screen

**Disposition: frozen W/D gate failed; no live integration and no match.** The bounded solver remains an opt-in diagnostic API; `SearchAgent` routing and defaults are unchanged. M1038 remains held.

The screen froze eight disjoint chronological public views from complete M955 development games before invoking either arm. Each had an empty bag, 7–10 combined rack tiles, and absolute public lead at most 30 (the preregistered ceiling was 35). The views contain only the acting player's legal public information. Champion threshold-6 actions and the bounded win-first solver were evaluated with 1,500 ms proof caps; fixed-action outcome proofs assessed the selected actions.

| Measure | Result | Frozen gate |
| --- | ---: | ---: |
| Legal selected actions | 8/8 each | all legal |
| Completed root category proofs | 4/8 | at least 6/8 |
| Completed paired fixed-action proofs | 7/8 | at least 6/8 |
| Root category agrees with its action proof | 4/4 completed roots | all completed roots |
| Comparable strict W/D upgrades | 0 | at least 2 |
| Comparable category regressions | 0 | zero |

All seven comparable candidate and champion action categories tied. Four roots completed; their wall times were 5.6–312.1 ms. Four others reached the cap (about 1.505–1.510 s) and returned legal immediate-score fallbacks. One champion action proof also capped, leaving seven comparable pairs. Thus the solver showed category correctness where complete, but no action-level outcome advantage, and its root proof completion rate missed the frozen feasibility gate. No strength inference is justified.

The M1057 focused Rust category/pass/fallback/oracle tests, Python bridge test, and native release build passed before this screen. No seed was reserved or invoked. The bounded API was not added to production decision routing. Evidence: `M-1058_frozen_positions.json`, `M-1058_progress.jsonl`, `M-1058_profile.json`, `M-1058_narrow_lead_winfirst_screen_preregistration.md`, and `mitsake/scripts/m1058_narrow_lead_winfirst_screen.py`.

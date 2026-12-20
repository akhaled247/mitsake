# M1225 whole-decision deadline smoke closeout

**Disposition: INTEGRITY STOP before treatment search.** On smoke fixture `12250001`, the Rust native profile rejected the treatment before entering search. `total_decision_deadline_ms` produced a dynamic remaining native cap rejected by the fixed M1016 eligibility guard. Control calls had run, but no treatment action or screen result exists. The smoke fixture is retired; no retry or 12-position screen under M1225.

The M1042 precedent does not use `total_decision_deadline_ms`: it keeps a fixed depth-2 cap and enables cooperative inner movegen, whose deadline uses an internal 15ms reserve. M1226 prospectively applies that exact known path on fresh fixtures. No strength inference or default change.

Evidence: `M1225_error.json`; runner `mitsake/scripts/m1225_whole-decision_deadline_crn_parallel_screen.py`.

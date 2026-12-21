# M1107 bag-empty competitive proof audit — closeout

**Decision: no solver source change retained.** Four frozen competitive public views were replayed: one loss and one win control from each Quackle and SIMMING panel. All four historical actions matched a unique legal play from the bag-empty public state. No seeds or games were used.

| Opponent / seed | Historical result | Tiles / lead | Root WDL | Exact-spread root | Recorded-action continuation | Strict proven loss miss |
|---|---:|---:|---|---|---|---|
| Quackle / 20301805 | L (-15 game spread) | 10 / +1 | Win, complete | Censored | Loss, complete | No: independent root spread cross-check censored |
| Quackle / 20301823 | W (+26) | 7 / -15 | Win, complete | Win, complete | Loss, complete | No: actual game was won; one proven counterfactual win in a control |
| SIMMING / 20301836 | L (-20) | 8 / -21 | Incomplete | Censored | Loss, complete | No: best root outcome remains unknown |
| SIMMING / 20301840 | W (+35) | 7 / +16 | Win, complete | Win, complete | Win, complete | No |

Two of two completed root WDL proofs agreed with completed exact-spread search. The frozen gate required a completed root WDL win, exact-spread confirmation, and a completed non-winning recorded-action continuation on an actual loss. None met all three conditions. The Quackle loss is suggestive: WDL search found a win and the recorded action is exactly losing, but exact-spread root confirmation did not complete. The verified alternative in the Quackle control did not change a game loss into a win.

The 5,000 ms native cap was censored on two root spread calls and one WDL call. Host call wall was 10.7–19.6 seconds for several nominally 5-second calls; the same records' native elapsed telemetry was 0–5 seconds. Historical decision wall was only 8.4–10.4 ms. This timing disagreement and cap overrun block any clock-safe integration or claim of additional wins proven within the same decision wall. The existing outcome-proof API remains available; champion defaults are unchanged.

Validation: `mitsake/tests/test_endgame.py` passed 5 tests after the diagnostic-only experiment; native release `endgame::tests` passed 33 tests with `PYO3_PYTHON` and `PYTHONHOME` set to the installed runtime. Full Python suite: 1,974 passed, 10 skipped, 3 failed. Two unrelated failures report missing M1011 telemetry and M1013 activation symbols in the installed native extension; the third reads pre-existing seed text in dirty root `AGENTS.md`. The scoped endgame tests passed. No source patch remains from the attempted opt-in.

Artifacts: frozen preregistration and public views, bounded-call progress/results, and wrong-interpreter preflight are adjacent to this file; runner scripts are `mitsake/scripts/m1107_freeze_competitive_bagempty.py` and `mitsake/scripts/m1107_bagempty_proof_audit.py`. The frozen selection has only two losses and is not broad strength evidence. Next, collect more complete Quackle/SIMMING bag-empty loss views and improve proof speed/measurement before considering a deadline-bounded outcome-first opt-in.

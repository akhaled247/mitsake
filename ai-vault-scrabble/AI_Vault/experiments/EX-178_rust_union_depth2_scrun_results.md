# EX-178 — rust union depth-2 SC-RUN results

**Artifact:** `bench-external/EX-178_scrun_20263351_4games.json`  
**Opponent:** `macondo-simming`  
**git:** `60a68cb`

## Mean spread (95% CI)

**+57.75** (**−21.9** to **+137.4**)

| W-D-L | Score rate |
| --- | --- |
| 3–0–1 | 0.75 |

## Gate (4g SC-RUN)

**ambiguous** on spread CI (n=4); point estimate strongly favors search vs session 75 EX-171 SC-RUN (**−15.0**).

## Engineering note

Rust `equity_score_union` + `search_choose_depth2` wired (M-73/74). Median wall/game on this SC-RUN ~**729 s** (game 0 **130 s**; others 657–1085 s).

## Next

10g confirm **EX-178** (`20263351+`) preregistered in `EX-178_rust_union_depth2_confirm_preregistration.md`.

---
title: Next actions (ENABLE legacy)
audience: agent
agent_load: skip
---

# Next actions

Do not retune HY-001 on the existing 30 games. Do not rerun EX-013 or EX-014. Do not vendor CSW. Do not raise `EXACT_ENDGAME_TILE_THRESHOLD`. Do not change `reply_eval`. Do not change the default `rollout_utility` (D-016).

## Current focus (six-month / P1)

- **EX-036 prefix (done, D-036):** REJECT `max_equity`; paired Δspread **−25.8**. See `experiments/EX-036_reply_model_results.md`. **Next:** preregister EX-037 (single non-reply lane).
- **P0 baseline (done):** `20261601`–`20261640`, mean spread **−49.25** — `BENCH-champion_vs_heuristic_20261601_results.md`.

1. **Blocked on a human choice:** challenge penalty under WESPA V5.1 §3.10.13(b). Options are in `WESPA_V5_1_TOURNAMENT_GAPS_2026-10-12.md`. Do not implement challenge until one is picked.
2. **Done session 15:** transposition-table audit. No root mismatch found, so no bound flags (D-015). Shared-memo key holes fixed. B-004 cache token fixed. Open-source review, lessons, and the preflight in `README.md` are written. No match.
3. **Done session 16:** EX-014 / HY-015 preregistered.
4. **Done session 17:** `root_playout_spread` implemented and tested against `Game.apply`. Match ran. Paired mean +0.10, 95% CI −0.096 to +0.296, 1/40 games changed. Inconclusive. D-016 keeps `legacy`.
5. **Done session 18:** three-position profile (`profile_search_three_positions_2026-10-13_session18_*.json`). EX-015 paired trial samples inconclusive (D-017).
6. **Done session 19:** EX-016 isolated CRN reject (D-018). Decision-local sampling in `search_sampling.py`; match + mechanism probe on disk.
7. **Done (HY016-design):** **EX-017** preregistered — bounded depth-2 rollout (`rollout_depth_ms_cap=2500`), legacy control, no CRN/isolated. Artifact: `experiments/EX-017_depth2_bounded_rollout_preregistration.md`.
8. **Done (EX017-revise):** Prereg consistency audit — `experiments/EX-017_preregistration_consistency_audit.md`.
9. **Done (session 21):** EX-017 opt-in implemented and profiled. Native wall ratio 3.878 > 2.05. Runtime estimate ~2448 s > 1200 s. **No match.** D-019. Do not rerun this cap. Do not adopt `pair_trial_samples` or `isolated_trial_sampling`.
10. **Done (session 22):** EX-018 `generate_plays_best` + parity tests. Native profile ratio **1.025**, runtime estimate **~1016 s**. Gates pass. **No match** (EX-018 scope). D-020. Champion still depth-1 `legacy`.
11. **Done (session 23):** EX-019 preregistered and matched. Combined wall **1361 s > 1200 s**. **Invalid** (D-022). Control spreads match EX-014. Do not rerun seed 20261010 for HY-016. Do not raise the 1200 s ceiling after seeing that run.
12. **Done (session 23):** EX-020 4-game prefix, seed **20261050**. Walls 51.62 s + 98.91 s. Estimate `× 10` = **1505 s > 1200 s**. No 40-game match (D-023).
13. **Next:** a **new** id that changes depth-2 cost (lower `rollout_depth_ms_cap`, or fewer candidates/trials) and times a match prefix **before** any 40-game strength sample. New strength seeds, not 20261010 or 20261050. HY-020 is eligible only inside that new id. Challenge penalty still needs a human.
14. **Done (session 24):** EX-021 audit, seed 20261120. Search overrides equity on **59.6%** of rollout decisions. Heuristic move is inside the top 6 on **every** decision. Branch 1.
15. **Done (session 24):** EX-022 lead floor `T=9.55`. Seed 20261160 treatment mean spread **−0.675**, CI crosses 0, combined wall **1339.8 s**. **No adoption** (D-024). Do not refit `T` on 20261130, 20261150, or 20261160. Win bar (+8 and CI lower > 0) is **not** met. Phase 5 has not started.
16. **Done (session 25):** EX-023 narrow flip and EX-025 one-trial full flip both missed non-inferiority and 1200 s (D-025). EX-024 not started. Flip stays off. Do not retune scope or trial count on seeds 20261210–20261260.
17. **Done (session 26):** EX-026 exact native replay of EX-021. No match. No adoption (D-026). HY-026 and HY-027 are mechanism findings only.
18. **Done (session 27):** EX-027 preregistered (HY-028). Isolation tests passed. Native 4-game prefix seed **20261310**: walls 37.16 s + 48.73 s. Point estimate ×10 = **859 s**. Per-game CV **0.455**, so the preregistered conservative estimate is **1250.1 s > 1200 s**. Disposition **STOPPED_AT_RUNTIME_GATE** / **NO_ADOPT** (D-027). Prefix spreads are not a strength result. Do not drop the CV rule and run seed 20261310 anyway. Do not cut trials under this id.
19. **Done (session 28):** EX-028 preregistered (HY-029) before the replay. No `SearchAgent.choose`. Spearman **0.0084**, cluster interval **−0.171 to 0.256**. **INCONCLUSIVE** (D-028). Wall 22.42 s. No adoption.
20. **Done (session 29):** EX-029 and EX-030 preregistered, then one native replay. Rank order changed on **96/109** (D-029). Two-trial notation changes **56/109**, override gap **0.266** (D-030). Wall 250.81 s. No adoption. Do not promote trials=2 or candidates=3 from that signal.
21. **Done (session 30):** EX-031 stopped at the runtime gate (D-031). Native pilot **134.297 s**. Projection **1611.56 s**. Main not started. No adoption. Do not report those two games as a margin result. Do not reuse seeds `20261431`–`20261448`.
22. **Done (session 31):** EX-032 stopped at its own measured gate (D-032). Heuristic-only pilot **106.588 s**. Projection **1279.06 s**. Main 16 not started. No adoption. Do not mine those two games for a margin.
23. **Done (session 32):** EX-033 main sample completed (D-033). Overall one-ply margin **−0.944**, CI **−1.673 to −0.326**. Late harm. Opening underpowered (17 positions). No stage-difference interval excludes 0. No adoption. Champion stays 6×4, both sampling flags false.
24. **Done (session 33):** EX-034 offline on the stored EX-033 rows (D-034). Agreement **0.429**. Disagreement mean **−1.654**. Negative mass is spread, not a few overrides. Exploratory score filter is not a confirmation. Champion unchanged.
25. **Done (session 34):** EX-035 held-out filter is **INCONCLUSIVE** (D-035). Mean **−0.112**, CI **−0.444 to 0.118**. No adoption. No strength match.
26. **Next:** study the reply model. Do not add another decision rule, do not deepen search, and do not retune the score filter. Champion stays 6×4, both sampling flags false. Challenge penalty still needs a human.
27. **Done (session 35):** landing copy matches the local ENABLE opponent. Static page tests passed. Browser click-through of `/` and `/play.html` is still open.
28. **Done (session 36):** analyze Opponent score field stays inside the sidebar. Measured in headless Chrome.

### A. Correctness and rules

| Order | Item | Why it waits |
| --- | --- | --- |
| A1 | Keep the endgame oracle. Add bound flags only with a failing root. | D-015. No witness yet. |
| A2 | Exchanges in the exact solver, only if a position shows an exchange beating pass and every play. Bag is empty in the solver, and exchange needs 7 tiles in the bag, so this may be empty. | Confirm the rule before coding. |
| A3 | Challenge state machine. | Human penalty choice. |
| A4 | Move-generation parity beyond the current fixtures. | Not a license to import Quackle or Macondo. |

### B. Playing strength

Hypotheses, not selected changes. None starts without a preregistration.

| Order | Item | Prerequisite |
| --- | --- | --- |
| B1 | Credit a playout when the root move empties the rack and the bag cannot refill. | Done as EX-014. Inconclusive. Do not extend it with a reply-side bonus under the same id. |
| B2 | Pair the same sampled racks across the top-k candidates. | Determinism test first. A match only if the claim is about score-rate. |
| B3 | Leave values and exposure. | Not the HY-001 games. A named external table is still a new experiment. |
| B4 | Opponent model other than max-score. | EX-012 stays inconclusive. |
| B5 | Endgame cap above 6, or Macondo-style bound flags and a tile-limited word graph. | A1, plus a profile of `solve_exact`. Quackle's static playout is not a substitute for exact search. |

### C. Performance and evaluation

| Order | Item | Prerequisite |
| --- | --- | --- |
| C1 | Profile before any new cache or native root generator. | EX-006 and B-004. |
| C2 | Paired matches record lexicon, seed, start seat, backend, truncation, and the interval. | Already partly true. Do not overwrite JSON. |
| C3 | Native max-score stays opt-in (D-011). | B-004's token must stay. |

Resume:

```text
Read session_checkpoints/2026-10-14-session34-ex035.md. EX-035 score filter is inconclusive on the held-out proxy. No adoption. Do not run the EX-027 40-pair match.
```

## Current NWL23 next action (2026-11-20; M743/M744 disposed)

1. Create a new three-family slate for M745, prioritizing a different mechanism from Search M742 and recording why M743/M744 infrastructure failures did not test their mechanisms.
2. Preserve M743's retired block 20297080-20297179 and M744's untested Pareto candidate-support mechanism; do not analyze partial outcomes or repeat closed fixtures.
3. Keep EX-182 criteria, quality floors, champion, and production defaults unchanged. Next fresh Macondo seed is 20297180.

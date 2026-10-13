# Next actions

Do not retune HY-001 on the existing 30 games. Do not rerun EX-013. Do not vendor CSW. Do not raise `EXACT_ENDGAME_TILE_THRESHOLD`. Do not change `reply_eval` or `rollout_utility`.

1. **Blocked on a human choice:** challenge penalty under WESPA V5.1 §3.10.13(b). Options are in `WESPA_V5_1_TOURNAMENT_GAPS_2026-10-12.md`. Do not implement challenge until one is picked.
2. **Done session 15:** transposition-table audit. No root mismatch found, so no bound flags (D-015). Shared-memo key holes fixed. B-004 cache token fixed. Open-source review, lessons, and the preflight in `README.md` are written. No match.
3. **Done session 16:** EX-014 / HY-015 preregistered (`experiments/EX-014_root_playout_spread_preregistration.md`). Control is `legacy`. Treatment name is `root_playout_spread`. Adoption bar is paired mean spread ≥ +10 and a 95% interval lower bound above 0, on 40 complete pairs vs heuristic. No implementation and no `match_eval` in that session.
4. **Next engineering task:** implement `root_playout_spread` only as section C of EX-014, then pass section 5 before any match. The fixture hook of `T` onto center `A` in a lexicon of `AT` must stay at legacy utility 2 and official difference 22. Do not change the `legacy` default inside the implementation session unless the match has already met the bar, and the match is not authorized until those tests pass.
5. **Roadmap after that task.** Correctness still outranks strength claims that use the affected code.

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
| B1 | Credit a playout when the root move empties the rack and the bag cannot refill. | EX-014 is the preregistration. Implement and pass section 5 before `match_eval`. EX-013 is not that experiment. |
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
Read session_checkpoints/2026-10-13-session16.md. EX-014 is preregistered and not implemented. Next code change is `root_playout_spread` as written there, then the section 5 tests. No `match_eval` until those tests pass. Challenge still waits on a penalty choice. Do not change the `legacy` default.
```

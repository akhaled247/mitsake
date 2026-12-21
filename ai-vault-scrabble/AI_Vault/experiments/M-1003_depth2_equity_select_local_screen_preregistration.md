# M-1003 — depth-2 opponent static-equity reply selection (`equity_select`) local screen

**Status:** PREREGISTERED **before** any M-1003 `SearchAgent.choose`, native rebuild for this route, or profile write. No Macondo, no official seeds, no champion/default change.

## Motivation (source-backed play quality)

- Macondo `bestStaticTurn` / inner simulation uses static-equity-ranked replies, not raw max-score greed (pinned v0.13.9 `turnplayer` path; EX-206/EX-207 isolation family).
- Mitsake `depth2_inner_eval=equity_select` is intended to model **opponent reply** by static equity while keeping **our counter** on max-score and spread trial utility.
- Prior tree behavior incorrectly applied static-equity selection to **both** reply and own-response plies when `inner_charge_opp=false`. M-1003 corrects that split in `depth2_trial_value` (own-response uses max-score when only `equity_select` is active).

**Distinct from:** M-1001 `imm_backup`; M-1002 parallel movegen cache; M-998/`score_exch`; M-997 depth-1 `imm_backup`; full `static_equity` (both plies); Macondo `equity_charge` charge-only screens (M-932/M-933).

## Mechanism

| Arm | `depth2_inner_eval` |
| --- | --- |
| Control | `score` |
| Treatment | `equity_select` |

**Shared court:** `rollout_depth=2`, `candidates=12`, `trials=64`, `rollout_depth_ms_cap=6000`, `candidate_pool=equity_score_union`, `reply_eval=max_score`, `rollout_utility=legacy`, `depth2_objective=spread`, `depth2_transition=legacy`, one worker, `SCRABBLE_ENGINE=rust`.

**Code touch (cycle-owned):** `mitsake/scrabble_native/src/search.rs` — own-response ply uses static equity only when `inner_select_equity && inner_charge_opp` (i.e. `static_equity`, not `equity_select`).

## Local court

**Fixtures (12):** 100310007, 100310017, 100310027, 100310037, 100310047, 100310057, 100310067, 100310077, 100310087, 100310097, 100310107, 100310117.

**Generation:** `Game.new(seed=fixture_seed)`, **4** greedy plies, decision at current player with **bag ≥ 7**.

**Search seed:** `fixture_seed ^ 0x1003A000` (recorded in profile).

**Forbidden fixture families:** 100110xxx, 100210xxx, 9981xxxx, 9971xxxx, 996*, M-951 bag-empty public states, official **20301075–20301394** and retired Macondo blocks.

## Prospective gates

**Correctness**

1. Focused pytest nodes for M-1003 / M-220 equity-select split **pass** after native rebuild.
2. Each position: consecutive paired runs identical control and treatment action digests.

**Effect (local proxy; not Macondo strength)**

3. Root action differs on **≥ 3 / 12** positions (treatment vs control).
4. Paired mean reduction in root **static-equity regret** (best equity in traced union pool minus equity of selected play) **≥ 0.25** points vs control (position-mean Δ = control_regret − treatment_regret).

**Cost**

5. Geometric-mean paired treatment/control root-decision wall ratio **≤ 1.35**.
6. Worst single-position wall ratio **≤ 2.0**.

**Disposition:** any fail → **NO ADVANCE**; scoped revert of M-1003 `search.rs` hunks only; retain evidence. Pass → retain opt-in `equity_select` correction only; no default change.

## Artifacts

- Runner: `mitsake/scripts/m1003_depth2_equity_select_local_screen.py` (`--validate-only` / `--execute`).
- Results: `experiments/M-1003_profile.json`, `M-1003_profile.md`, closeout on fail `M-1003_depth2_equity_select_closeout.md`.
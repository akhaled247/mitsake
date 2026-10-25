# M-122 — Go/no-go: rust `level5_mix` reply in depth-2 trials

**Session:** S-RUNG13-RUST-COURT / M-122 (2026-10-23)  
**Git:** `4818b79` (dirty)  
**Decision:** **NO-GO** for M-123 (implement rust `level5_mix` in this phase)

---

## Label

**NO-GO** — do **not** implement rust `level5_mix` in depth-2 for **S-RUNG13-RUST-COURT**. Skip **M-123**, **M-124**, **M-126**, **M-127** (EX-192 track). Proceed with **EX-191** (equity-gap on rust court) only.

---

## Python reference behavior (must match for any future GO)

| Piece | Location | Behavior |
| --- | --- | --- |
| Mix pick | `scrabble_engine/agents.py` — `_level5_mix_pick` | `random.Random(hash(rack_key) & 0xFFFFFFFF).choices(range(n), weights=…)` |
| Depth-2 ply-1 reply | `_opponent_reply_after_our_move` (`reply_eval=="level5_mix"`) | `generate_plays` → sort by `(equity, score, tie_key)` desc → top **3** → weights **(0.5, 0.3, 0.2)**[:n] → pick → reply score |
| Depth-1 rollout | `_rollout_trial_value` (`level5_mix` branch) | Same reply logic; value `move.score - reply_score + leave` |
| Agent guard | `SearchAgent.__init__` | `level5_mix` allowed only with `rollout_depth=2` and `rollout_utility=legacy` |
| Rust eligibility today | `_rust_rollout_eligible` | **`reply_eval == "max_score"`** — `level5_mix` forces **Python** depth-2 (EX-185 lesson) |

---

## Rust today (gap)

| Piece | Location | Today |
| --- | --- | --- |
| Depth-2 trial reply | `scrabble_native/src/search.rs` — `depth2_trial_value` | **`generate_plays_best`** → max-score-style best reply, then counter + bag draws |
| Depth-1 fallback trial | `legacy_trial_value` | **`generate_plays_max_score`** |
| Depth-2 entry | `search_choose_depth2` | No `reply_eval` parameter |
| PyO3 | `scrabble_native/src/lib.rs` — `search_choose_depth2` | kwargs: pool, pair samples, equity gap (M-120); **no reply mode** |

**GO would require:** thread `reply_eval` (or bool `level5_mix`) through `search_choose_depth2` → `evaluate_depth2_candidate_trial` → `depth2_trial_value` (+ cap-hit fallback path), implement full-play enumeration + equity rank + deterministic mix pick in Rust, extend `_rust_rollout_eligible()` and `native_search_choose_depth2`, plus **M-124** parity fixtures.

---

## Evidence vs lead court

| Panel | Court | Mean spread (95% CI) | Search path |
| --- | --- | --- | --- |
| **EX-182** SC-RUN | rust, `max_score`, k=12 depth-2 | **+61.3** (cited in EX-185 results md) | rust |
| **EX-185** SC-RUN | depth-2 + **`level5_mix`** | **+56.8** (+23.8 to +89.7) | **Python** only |
| EX-185 mechanism | — | **100%** `depth2_cap_hit_fraction` per game | cap-bound depth-1 fallback + mixed reply |

Porting `level5_mix` to rust does **not** obviously improve on the **current rust lead court** strength signal; it mainly removes the Python-only promotion path. Cost is high; upside vs **EX-191** is weak on prior panels.

---

## Effort estimate (if revisiting)

| Work | Estimate |
| --- | --- |
| Rust reply branch + rack-key RNG parity | **1 session** |
| PyO3 + bridge + `_rust_rollout_eligible` | **0.5 session** |
| M-124 parity tests (≥2 fixtures) | **0.5–1 session** |
| **Total** | **2–3 sessions** (matches plan “HALT M-123 if >2 sessions”) |

---

## Risks (why NO-GO now)

1. **Per-trial cost:** Python `level5_mix` uses **full** `generate_plays` per reply; rust depth-2 today uses **`generate_plays_best`**. Under **1200 ms**, EX-185 already had **100%** cap hits — adding full enumeration in rust trials likely **worsens** cap utilization (opposite of M-110/M-118 throughput goal).
2. **Parity surface:** Equity tie-break, top-3 truncation, blank rack keys, and `hash(rack_key)` must match Python bit-for-bit for panel trust.
3. **Priority:** **M-120/M-121** unlocked **EX-191** on rust with one knob (`depth2_equity_gap_max=10.0`); that track is unblocked and aligned with cap-hit profiling (M-118/M-121).
4. **Historical halt:** EX-161 halted depth-1-only `level5_mix` vs depth-2 court; EX-164 depth-1 package crushed. Reply-mix is a **narrow** hypothesis, not a general throughput win.

---

## If owner overrides to GO later

Minimum file list:

- `scrabble_native/src/search.rs` — `depth2_trial_value`, `legacy_trial_value`, `search_choose_depth2`
- `scrabble_native/src/evaluate.rs` (or `search.rs`) — equity-ranked top-3 + `level5_mix_pick`
- `scrabble_native/src/lib.rs` — pyfunction args/returns
- `scrabble_engine/native_bridge.py`, `scrabble_engine/agents.py`
- `tests/test_rust_depth2_level5_mix.py` (new)

Prereg: **EX-192** seeds `20263531+` (`benchmark-seeds.md`).

---

## Downstream

| Task | Action |
| --- | --- |
| **M-123** | **Skip** (blocker: M-122 NO-GO) |
| **M-124** | **Skip** |
| **M-126 / M-127** | **Skip** (EX-192) |
| **M-125 / EX-191** | **Proceed** when prereg ready |

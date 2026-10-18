# Todo: NWL23 migration + Macondo ladder through elite

**Initiative:** `NWL23-MACONDO-ELITE`  
**Plan:** [`tasks/plan.md`](plan.md)  
**Constraints:** [`CONSTRAINTS.md`](../CONSTRAINTS.md)  
**History:** [`tasks/archive/initiatives-completed.md`](archive/initiatives-completed.md)

```text
LOOP|initiative=NWL23-MACONDO-ELITE|open_tasks=38|phase=N-0|constraints=CONSTRAINTS.md|exit=macondo-elite|awaiting=build_N-0
```

## Phase N-0 — Bootstrap

- [ ] **N-0:** Record **D-NWL23-SUPERSEDE** in `DECISION_LOG.md` (MITSAKE/ENABLE ladder wins non-transferable; CSW24 later)  
  - **Scope:** XS  

### Checkpoint N-0

- [ ] `tasks/plan.md` + `tasks/todo.md` are the only active task files  

## Phase N-1 — Macondo stack (upgrade + data)

- [ ] **N-1:** Identify **latest stable** Macondo release; upgrade `.tools/` install; rebuild/replace `macondo-cgp-bot.exe`; pin version in `docs/plan/benchmark-opponents.md`  
  - **Accept:** Version string documented; `macondo.exe` runs  
  - **Verify:** `validate_macondo_cgp_bot.py` opening smoke on **NWL23** CGP (`lex NWL23`)  
  - **Scope:** M  

- [ ] **N-2:** `scripts/vendor_macondo_nwl23_data.py` — download **NWL23.kwg** + **NWL23.klv2** (liwords CDN URLs + byte size log); idempotent install under Macondo `data/`  
  - **Accept:** Script + `tests/test_vendor_macondo_nwl23_data.py` (dry-run paths)  
  - **Scope:** S  

- [ ] **N-3:** Full bot smoke — `validate_macondo_cgp_all_bots.py` **without** `--fast-only`; **no** `effective_cgp_bot_code` on NWL path  
  - **Accept:** Exit 0; results note in `AI_Vault/experiments/NWL23_macondo_full_smoke_results.md`  
  - **Depends:** N-1, N-2  
  - **Scope:** S  

- [ ] **N-4:** Re-evaluate **HASTY_PLUS_ENDGAME** on upgraded Macondo — **CLEARED** or **SKIP** (`D-S4-HPEG` update)  
  - **Depends:** N-3  
  - **Scope:** XS  

### Checkpoint N-1

- [ ] Full Macondo bot inventory works on NWL23 CGP  
- [ ] Pytest floor green  

## Phase N-2 — Product lexicon switch (vertical slice 1)

- [ ] **N-5:** Add reproducible **NWL23** word source under `lexicons/` (text list or documented export from pinned kwg); attribution file  
  - **Accept:** `load_wordlist` succeeds; word count logged in vault note  
  - **Scope:** M  

- [ ] **N-6:** `default_lexicon_path()` → NWL23; `game_to_cgp(..., lexicon="NWL23")`; Macondo match/panel defaults  
  - **Accept:** Tests updated; no hardcoded ENABLE1 in CGP path for default play  
  - **Files:** `scrabble_engine/lexicon.py`, `macondo_cgp.py`, `macondo_match.py`, scripts using default lexicon  
  - **Scope:** M  

- [ ] **N-7:** User-facing copy + README + `CHAMPION_REGISTRY` lexicon row → NWL23  
  - **Scope:** S  

- [ ] **N-8:** Pytest + rust parity smoke on NWL23 defaults  
  - **Verify:** `pytest -q` exit 0; `SCRABBLE_NATIVE=1` if required by CONSTRAINTS floor  
  - **Depends:** N-5, N-6  
  - **Scope:** S  

### Checkpoint N-2

- [ ] Local play/analyze/match_eval default to NWL23  

## Phase N-3 — Bot reasoning alignment

- [ ] **N-9:** `AI_Vault/NWL23_BOT_POLICY_ALIGNMENT.md` — leaves, equity, reply, endgame, stochastic bots vs `SearchAgent` defaults  
  - **Accept:** Action items for N-10; CSW24 extension notes  
  - **Scope:** S  

- [ ] **N-10:** Wire **NWL23 leave values** into `evaluate.py` / `SearchAgent` (read klv2 or generated table; remove ENABLE-only placeholder as default)  
  - **Accept:** Unit tests on known racks; no regression on rules tests  
  - **Depends:** N-2, N-9  
  - **Scope:** L → split if >5 files  

- [ ] **N-11:** Remove or **lexicon-gate** ENABLE fallbacks (`effective_cgp_bot_code`, `vendor_macondo_enable1_leaves`) so NWL23 panels use **full** simming bots only  
  - **Accept:** Test: NWL23 + `SIMMING_BOT` full game without fallback when bag empty  
  - **Depends:** N-3, N-10  
  - **Scope:** S  

### Checkpoint N-3

- [ ] Equity source documented; Macondo panels match bot capabilities  

## Phase N-4 — Benchmarks & guardrail

- [ ] **N-12:** Register NWL23 seed blocks in `benchmark-seeds.md` (P0 + ladder starting **`20262231`**); update `CONSTRAINTS.md` SC-1 row for NWL P0  
  - **Scope:** S  

- [ ] **N-13:** **EX-090** prereg + P0 remeasure (40 games, search vs heuristic, NWL23) — guardrail only  
  - **Accept:** JSON + results md; **no** default change from guardrail alone  
  - **Depends:** N-8, N-12  
  - **Scope:** M  

### Checkpoint N-4

- [ ] NWL23 P0 baseline on disk  

## Phase N-5 — Depth policy (package compare)

- [ ] **N-14:** **EX-091** prereg — `ex_macondo_depth_compare.py` vs `macondo-level5-prob`, seeds `20262231+`, d1@2500 vs d2@1200  
  - **Accept:** BREAKOUT / CONTINUE / ambiguous recorded; `ladder_search_depth` for climb  
  - **Depends:** N-3, N-12  
  - **Scope:** M  

### Checkpoint N-5

- [ ] Depth kwargs chosen for ladder arms (per EX-091 gate or champion d1 if ambiguous)  

## Phase N-6 — Re-climb fast ladder (NWL23)

- [ ] **N-15:** EX-092 — `macondo-hasty` (Lua path; NWL CGP)  
- [ ] **N-16:** EX-093 — `macondo-no-leave`  
- [ ] **N-17:** EX-094 — level1-common … level4-common (batch or split)  
- [ ] **N-18:** EX-095 — level1-prob … level4-prob  
- [ ] **N-19:** EX-096 — `macondo-level5-prob` (kwargs from N-14)  

**Gate:** `classify_prefix_panel` **significant_win** per rung; stuck → one preregistered improvement EX (new id), not knob-twiddling.

### Checkpoint N-6

- [ ] `S4_ladder_state.md` **NWL23** section: cleared through level5-prob  

## Phase N-7 — Timing + simming probe + reorder

- [ ] **N-20:** **EX-106** SC-RUN — wall time per move/game: simming vs fast-ml vs elite  
  - **Accept:** Results md with **tentative** climb order  
  - **Scope:** S  

- [ ] **N-21:** **EX-107** — **1 game** vs `macondo-simming` (go/no-go + spread note)  
  - **Depends:** N-20  
  - **Scope:** S  

- [ ] **N-22:** If probe says fast-ml/elite faster — **EX-108** `macondo-fast-ml`, **EX-109** `macondo-elite` prefix (10 games) **before** simming rungs; else follow `LADDER_ORDER` simming first  
  - **Accept:** Decision recorded in `DECISION_LOG` / results md  
  - **Depends:** N-20, N-21, N-19  
  - **Scope:** M  

### Checkpoint N-7

- [ ] Climb order for heavy bots documented  

## Phase N-8 — Simming rungs + elite exit

- [ ] **N-23:** EX-110–EX-114 — simming family per prereg; return here if deferred in N-22  
  - **Gate:** significant_win or improvement loop  
  - **Scope:** L (multi-session)  

- [ ] **N-24:** **EXIT** — **significant_win** vs `macondo-elite` on preregistered prefix (EX-109 or **EX-115** if elite not yet cleared)  
  - **Accept:** Artifact + `DECISION_LOG` **D-NWL23-ELITE**; initiative **COMPLETE**  
  - **Depends:** N-22, N-23 as needed  
  - **Scope:** M  

### Checkpoint N-8 (DONE)

- [ ] Elite rung cleared on NWL23 with full Macondo bots  
- [ ] `docs/intent/scrabble-ai.md` + CONSTRAINTS mission lexicon NWL23  
- [ ] Session checkpoint + `DONE` packet per `COMMS_PROTOCOL.md`  

## Phase N-9 — Optional guardrail

- [ ] **N-25:** Heuristic 4-game sanity on NWL23 when/if promoting depth-2 from ladder (non-blocking)  

## Deferred

- CSW24 migration (**post-elite**)  
- Matched-cap depth-1 vs depth-2 study (same ms cap)  
- Quackle (**D-S3-Q**)  

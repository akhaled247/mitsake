# Implementation plan: NWL23 ladder — simming rungs + elite exit

**Initiative id:** `NWL23-MACONDO-ELITE`  
**Active phase:** **`S-BELIEF-SEARCH-CORE`** (M-216-M-303+)
**Last phase:** **`S-SEARCH-CORE-REPLY-CAL`** (M-205–M-215) **DONE** 2026-10-25 — M-209 **HALT**; **EX-204** not run  
**Earlier phases:** M-1–M-204 **DONE** — see [phase index](#phase-index-detail-in-archive) and [`archive/plan-nwl23-phases-historical.md`](archive/plan-nwl23-phases-historical.md)  
**Status:** rung 12 CLEARED; rung 13 BLOCKED. EX-239 confirm was ambiguous (-22.0, 95% CI [-68.84, +24.84]). M-302 grouped ranker failed validation. EX-277 treatment +9.0 (95% CI [-64.41, +82.41]), control +59.8 ([-24.01, +143.61]), paired -50.8 (95% paired CI [-193.33, +91.73]); treatment compute was 27.28% below control, outside the preregistered 5% gate. M-309 is reframed as a 24-hour live-game forensic audit; it selects no strategy package and runs no strength panel.
**Quality contract:** [`CONSTRAINTS.md`](../CONSTRAINTS.md)  
**Task list:** [`tasks/todo.md`](todo.md)  
**Specs:** [`docs/spec/SPEC-rung13-rust-court.md`](../docs/spec/SPEC-rung13-rust-court.md), [`CAPABILITY-MAP-rung13-rust-court.md`](../CAPABILITY-MAP-rung13-rust-court.md), [`docs/spec/SPEC-engine-core-v2.md`](../docs/spec/SPEC-engine-core-v2.md), [`docs/spec/strength-phase-s4-macondo-ladder.md`](../docs/spec/strength-phase-s4-macondo-ladder.md), [`docs/plan/benchmark-opponents.md`](../docs/plan/benchmark-opponents.md), [`docs/plan/benchmark-seeds.md`](../docs/plan/benchmark-seeds.md)  
**Roadmap (post–rung 13 draft):** [`docs/spec/SPEC-mitsake-ladder-supremacy.md`](../docs/spec/SPEC-mitsake-ladder-supremacy.md) · ops dashboard `python mitsake/scripts/ops_dashboard/server.py` → http://127.0.0.1:8766/ (**Ladder roadmap** in toolbar + top panel)

**Victory so far:** EX-151/152 cleared `macondo-level5-prob` with depth-2 @ 1200 ms and `search_candidates=8` (panel court). See `session_checkpoints/2026-10-18-session72-nwl23-rung12-clear-ex151-152.md`.

---

## Operational snapshot (agents: read this file only)

**Latest evidence, 2026-11-06:** M-309 audit validated 25 live EX-263/264 games and 636 turns (0 excluded); replays were not included. EX-264 had 17/20 games lose an existing lead on an actual reply, 16/20 with a 70+ reply, and 16/20 with adjacent reply scores totaling at least 100. These are associations with wide game-level uncertainty, stratified by court; no intervention is selected. Candidate alternatives are absent from live telemetry. See [M-309 forensic report](../ai-vault-scrabble/AI_Vault/experiments/M-309_live_audit/M-309_live_forensic_report.md). The audit establishes no strength gain and does not clear rung 13.

**Owner decision 2026-10-31:** EX-239 remains frozen and runs under its original preregistration. Starting with the next hypothesis, use the two-lane [research exploration policy](../docs/spec/RESEARCH-EXPLORATION-POLICY.md): allow coherent multi-component packages and exploration up to 6000 ms per Mitsake decision, with an 8-hour effort budget, 2-hour five-game screen cap, and 4-hour 20-game exploration-confirm cap. Promotion remains on the frozen EX-182 Rust court and requires the existing significant-win confirm.

| Item | Value |
| --- | --- |
| Rung 12 | **CLEARED** (EX-151/152) |
| Rung 13 | **BLOCKED** -- need **`significant_win`** on the official EX-182 court. EX-262 exploration confirms were inconclusive and did not clear the rung. |
| Active phase | S-BELIEF-SEARCH-CORE - M-309 live audit complete; M-310 collection design preregistered; M-311 live data collection active. M-301 replacement test `20265956-20265963` remains sealed. Promotion remains frozen on EX-182. |
| Last phase | **S-SEARCH-CORE-REPLY-CAL** DONE — M-209 **HALT** Track C; **EX-204** not run |
| Next seeds | M-301 replacement test `20265956-20265963` remains sealed. EX-277 screen `20266109-20266113` consumed; conditional blocks `20266114-20266138` retired. EX-278 blocks `20266139-20266168` retired unused. M-310 observation `20266169-20266188` reserved; next fresh strength seed `20266189`, to register before strength preregistration and implementation. |
| Frozen simming court (panel) | **EX-182** — Rust depth-2 @ 1200 ms, 12 candidates, 8 trials, `equity_score_union` (see vault **EX-182** prereg) |
| Static rung 12 court | **EX-151** package |
| Deferred | Rungs 14–18, **M-20+** until rung 13 clear |

### Phase index (detail in archive)

| Phase | Tasks | Status | Plan / todo detail |
| --- | --- | --- | --- |
| S-SEARCH-CORE-REPLY-CAL | M-205–M-215 | DONE | [`todo.md`](todo.md) · [archive § S-SEARCH](archive/plan-nwl23-phases-historical.md) |
| S-RUNG13-SIMMING-CLOSE | M-189–M-204 | DONE | archive |
| S-TIER-B-POMDP-CORE | M-170–M-186 | DONE | archive |
| S-TIER-B-SEARCH | M-154–M-169 | DONE | archive |
| S-TIER-A-MINOR | M-145–M-153 | DONE | archive |
| S-RUNG13-SERIAL-B | M-130–M-144 | DONE | archive |
| S-RUNG13-RUST-COURT | M-118–M-129 | DONE | archive |
| S-ENGINE-CORE-V2 | M-110–M-117 | DONE | archive |
| Older phases | M-1–M-105 | DONE | [`archive/`](archive/) |

**Full narrative plan (1200+ lines):** [`archive/plan-nwl23-phases-historical.md`](archive/plan-nwl23-phases-historical.md) — `agent_load: skip` unless debugging history.

### New phase checklist (owner)

1. Add `## Phase <ID> (active)` to [`todo.md`](todo.md) with tasks.
2. Add matching `## Phase <ID>` section to this file (goal, exit, dependency graph) **or** short pointer to spec.
3. Update `LOOP|...|status=ACTIVE|phase=<ID>|next=M-###` in todo header + [`AGENT_CURRENT.md`](../ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md).
4. Register seeds in [`benchmark-seeds.md`](../docs/plan/benchmark-seeds.md) before bench JSON.

## Phase S-BELIEF-SEARCH-CORE (active)

**Goal:** discover a stronger Rust search package for rung 13 under the existing exploration quality and promotion rules. M-309 is a time-boxed (24 hours from 2026-11-06) diagnostic exception focused on why Mitsake loses spread to Macondo. It does not implement a strategy, tune weights/defaults, or run a panel. Use live panel data as primary evidence and keep replay traces diagnostic-only. Subsequent strategy experiments, if justified, return to the approved exploration policy; rung 13 still requires a separately preregistered significant-win confirm on frozen EX-182.

**Ordered slices:** M-216 through M-303 prior mechanisms and data studies; M-304 EX-274 parallel GADDAG lanes (crushed; speed gate failed); M-305 EX-275 empirical WDL (ambiguous; compute mismatch); M-306/307 EX-276 (not crushed; compute mismatch; replayed); M-308/EX-277 chess move-instability clock (not crushed; compute mismatch; replayed); M-309 live forensic audit (25 games, 636 valid turns, no strength claim; report and corpus in `M-309_live_audit/`); M-310 preregisters fixed-court live data collection; M-311 executes it. The EX-278 strategy route was superseded; seeds `20266139-20266168` retired unused. Use M-309/310 live evidence to select the next strategy hypothesis rather than expanding into algorithm surveys by default.

**Exit:** continue exploring and testing new hypotheses under the policy's effort and wall-time caps. Each package receives a documented go/no-go with focused correctness gates, required quality-floor verification, diagnostics, actual compute, replay, and a matched-budget panel disposition. A rung clear still requires a separately preregistered promotion confirm to meet mean spread ≥ +8 and 95% CI lower > 0 on the frozen EX-182 Rust court.

### Next research order (based on panel evidence and the supplied bibliography)

1. **Do not repeat EX-270 exact candidate-board bingo sampling or EX-276 board-stratum support generation.** EX-270 was crushed and overran deadlines; EX-276 treatment used 73.90% more search time than control, hit the cap on 92.86% of decisions, and averaged 9,727ms/decision.
2. **Do not retune the EX-271 rack-point control variate.** It was crushed at −46.4, increased variance by 3.2%, and cost 18.9% more search compute than the raw-value control.
3. **Use a grouped supervised dataset before fitting a learned evaluator.** M-300 collected 19 training and 8 validation games plus 8 original test games, which were retired after pre-freeze aggregate audit access. M-301 collected eight replacement test games at `20265956-20265963` and sealed them; M-302 must freeze its full evaluation pipeline before opening those rows. M-299?s five groups remain training-only.
4. **Keep promotion separate.** Exploration can select or reject packages, but rung 13 still requires a fresh significant-win confirm on the frozen EX-182 court.

Deprioritize more generic chess endgame optimizations and Go-style neural MCTS for the immediate next experiment. LMR, aspiration/PVS, TT, B*, CVaR, hidden-rack search, and bingo-threat extension have already been tried with crushed, fidelity-failed, or ambiguous results. Keep the full user-supplied bibliography in [`RESEARCH_INDEX.md`](../ai-vault-scrabble/AI_Vault/RESEARCH_INDEX.md), including sources not used in the ordered sequence.

### Verification

```text
cd mitsake
.\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q
```

### EX-270 disposition (2026-11-05)

EX-270 exact candidate-board bingo strata were crushed (?58.4; 95% CI ?141.24..+24.44; score rate .20, 1?4). Control was ?108.8 (95% CI ?227.68..+10.08; rate .20, 1?4). The paired delta was +50.4 (95% CI ?133.32..+234.12), diagnostic only because treatment used 2.57? the mean search compute and violated the timing gate (39/60 decisions >100ms late; p99 15,194.7ms). Treatment had 55/60 cap hits, 2,560 completed parallel jobs, and 62,848 depth-1 fallbacks. All ten games were replayed; treatment replay MAE was 70.0 and control 36.8. No confirms, guardrail, or promotion. Retire EX-270 conditional blocks; next fresh seed 20265826. See [EX-270 results](../ai-vault-scrabble/AI_Vault/experiments/EX-270_parallel_board_bingo_results.md).

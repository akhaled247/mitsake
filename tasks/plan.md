# Implementation plan: NWL23 ladder — simming rungs + elite exit

**Initiative id:** `NWL23-MACONDO-ELITE`  
**Active phase:** **`S-BELIEF-SEARCH-CORE`** (M-216-M-229)
**Last phase:** **`S-SEARCH-CORE-REPLY-CAL`** (M-205–M-215) **DONE** 2026-10-25 — M-209 **HALT**; **EX-204** not run  
**Earlier phases:** M-1–M-204 **DONE** — see [phase index](#phase-index-detail-in-archive) and [`archive/plan-nwl23-phases-historical.md`](archive/plan-nwl23-phases-historical.md)  
**Status:** rung 12 **CLEARED**; rung 13 **BLOCKED** (EX-221 −101.4, 95% CI −161.9..−40.9, crushed); M-226 active
**Quality contract:** [`CONSTRAINTS.md`](../CONSTRAINTS.md)  
**Task list:** [`tasks/todo.md`](todo.md)  
**Specs:** [`docs/spec/SPEC-rung13-rust-court.md`](../docs/spec/SPEC-rung13-rust-court.md), [`CAPABILITY-MAP-rung13-rust-court.md`](../CAPABILITY-MAP-rung13-rust-court.md), [`docs/spec/SPEC-engine-core-v2.md`](../docs/spec/SPEC-engine-core-v2.md), [`docs/spec/strength-phase-s4-macondo-ladder.md`](../docs/spec/strength-phase-s4-macondo-ladder.md), [`docs/plan/benchmark-opponents.md`](../docs/plan/benchmark-opponents.md), [`docs/plan/benchmark-seeds.md`](../docs/plan/benchmark-seeds.md)  
**Roadmap (post–rung 13 draft):** [`docs/spec/SPEC-mitsake-ladder-supremacy.md`](../docs/spec/SPEC-mitsake-ladder-supremacy.md) · ops dashboard `python mitsake/scripts/ops_dashboard/server.py` → http://127.0.0.1:8766/ (**Ladder roadmap** in toolbar + top panel)

**Victory so far:** EX-151/152 cleared `macondo-level5-prob` with depth-2 @ 1200 ms and `search_candidates=8` (panel court). See `session_checkpoints/2026-10-18-session72-nwl23-rung12-clear-ex151-152.md`.

---

## Operational snapshot (agents: read this file only)

| Item | Value |
| --- | --- |
| Rung 12 | **CLEARED** (EX-151/152) |
| Rung 13 | **BLOCKED** -- need **`significant_win`** confirm; EX-220 paired worlds **crushed** (−56.0, 95% CI −120.0..+8.0); EX-221 expanded exact endgame **crushed** (−101.4, 95% CI −161.9..−40.9) |
| Active phase | **S-BELIEF-SEARCH-CORE** -- M-216-M-225 dispositions/prereg complete; EX-221 activated in 4/5 games (5 solves, 669,717 nodes, 42.13s), but the worst screen loss happened before exact search and a replay solve took 7.76s; M-226 public-play-conditioned rack posterior is next |
| Last phase | **S-SEARCH-CORE-REPLY-CAL** DONE — M-209 **HALT** Track C; **EX-204** not run |
| Next seeds | EX-222 registered `20263901`-`20263920`; guardrail blocks `20263921`-`20263930` consumed; next new block begins `20263931` |
| Frozen simming court (panel) | **EX-182** — rust depth-2 @ 1200 ms, `search_candidates=8` (see vault **EX-182** prereg) |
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

**Goal:** clear rung 13 by changing the search mechanism, not by tuning trials, time caps, or equity gaps on the stalled policy class.

**Ordered slices:** M-216 environment/baseline → M-217 EX-182 replay audit → M-218 upstream mechanism survey → M-219 package design/preregistration → M-220 test-first Rust implementation → M-221 gates/guardrail → M-222 rung panel/timelines/results → M-223 disposition and next-loop routing → M-225 EX-222 preregistration → M-226 posterior implementation → M-227 gates → M-228 panel/timelines → M-229 disposition.

**Exit:** one preregistered search-core package receives a documented go/no-go decision from a full 10-game rung-13 panel, with pytest green and same-seed timeline evidence. A rung clear requires mean spread ≥ +8 and 95% CI lower > 0.

### Verification

```text
cd mitsake
.\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q
```

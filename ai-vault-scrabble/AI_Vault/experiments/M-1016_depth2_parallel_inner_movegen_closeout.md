# M-1016 — parallel inner lane `generate_plays_best` closeout

**Status:** CLOSED / **GATES_PASSED** / **RETAIN OPT-IN** (no default, no strength claim).

## Hypothesis

Opt-in `search_depth2_parallel_inner_movegen=True` speeds serial depth-2 **inner-trial** `generate_plays_best` via 4-worker lane partitioning (`generate_plays_best_with_context_parallel`) without changing root actions or completed trial work.

## Held-out screen (one invocation)

**Cohort:** **101710007–101710117** (12); search seed `fixture ^ 0x1017B000`.

| Metric | Result |
| --- | --- |
| Action parity (control vs treatment, all positions) | **12/12** digest match |
| Repeatability (paired control / paired treatment) | **pass** |
| `simulations` | **768** every arm |
| `depth2_trials_fallback_depth1` | **0** |
| `depth2_cap_hit` | **false** |
| Wall geomean ratio | **0.6164** |
| Wall 95% bootstrap CI | **[0.5816, 0.6588]** |
| Wall worst ratio | **0.7903** |
| CPU geomean ratio | **1.6078** (descriptive; wall-primary gate) |

**Gates:** wall geomean **≤ 0.95** **pass**; CI upper **< 1.00** **pass**; worst **≤ 1.25** **pass**; work/parity **pass**.

## Verdict

**RETAIN OPT-IN** for later external evaluation. Not Macondo strength; not champion/default change; not commit in this cycle.

## Provenance

- Prereg: `M-1016_depth2_parallel_inner_movegen_local_screen_preregistration.md` (SHA-256 `78de814a60fd74080f17a9415d8a3aed3b53a95728346752f01214757e153800`)
- Performance: `M-1016_performance.json`, `M-1016_performance.md`
- Native `.pyd` (post-build): SHA-256 `fd830db7d4b4e83507554baa6a421c28286a4004da817e0e30309475a52a631d`
- `git_head` `cf6cd80f7ba9545256b1a399a4bfde6c51121958`, dirty worktree

## Commands

```text
cd mitsake
.\.venv\Scripts\python.exe -m maturin develop --release
.\.venv\Scripts\python.exe -m pytest tests/test_m1016_depth2_parallel_inner_movegen.py -q
.\.venv\Scripts\python.exe scripts/m1016_depth2_parallel_inner_movegen_screen.py --validate-only
.\.venv\Scripts\python.exe scripts/m1016_depth2_parallel_inner_movegen_screen.py --execute
```

Focused pytest: **4 passed**. Rust unit `parallel_inner_best_matches_serial_best_play`: **pass** (via pytest subprocess).

## Limits

Greedy midbag fixtures only; warm trie; wall time improved while process-CPU rose (~1.6× geo) from parallel overhead. Does not establish complete-game thinking time or playing strength. Next external question: fresh Macondo prereg (**20301435+**) if strength evaluation is warranted — not inferred from this screen.

## M-1015 route correction (same cycle)

**EX-232** `incremental_cross_masks`: ambiguous confirm (**−2.35**, CI includes 0); **closed/excluded** for follow-on inner-movegen performance routes. Documented in M-1015 closeout, TASK, AGENT_CURRENT, RESEARCH_LOG.
# M-1002 closeout — parallel trial worker movegen context cache

**Verdict:** **GATES_FAILED / NOT_SUPPORTED** — parity pass, primary speed gate fail. Opt-in Python→native wiring **reverted** after measurement (worker scope + validation in `search.rs` remain inert).

## Hypothesis

Per-worker `MovegenBoardContext` reuse inside parallel EX-182 legacy trials reduces whole-decision wall time without changing root actions or trial accounting.

## Evidence

| Gate | Result |
| --- | --- |
| Parity (96/96 pairs) | **PASS** — identical notation/digest, trials_full/fallback, cap_hit |
| Median-of-position-medians wall ratio ≤ 0.95 | **FAIL** — **1.0099** |
| Treatment p90 ≤ control p90 + 5% | **PASS** — relative **+4.07%** |

**Action quality proxy:** zero root action changes across all parity pairs (treatment equals control move).

**Limitations:** wall-only (no process CPU); warm lexicon/trie; not Macondo; cohort is greedy midbag fixtures only; magnitude near unity — no credible throughput win.

## Artifacts

- `M-1002_parallel_trial_movegen_context_cache_preregistration.md`
- `M-1002_profile.json` / `M-1002_profile.md`
- Runner: `mitsake/scripts/m1002_parallel_trial_movegen_cache_screen.py` (historical; used transient wiring during execute)

## Next

Select a **distinct** mechanism (not M-990–M-993 cross-mask, not M-1001 `imm_backup`, not this cache route). Macondo remains blocked on context-deadline integrity.
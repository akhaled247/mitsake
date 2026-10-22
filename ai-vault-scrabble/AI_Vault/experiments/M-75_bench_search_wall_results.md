# M-75 — union court micro-bench (EX-166 / EX-178 kwargs)

**Artifact:** `M-75_bench_search_wall_d55ce37.json`  
**Command:**

```text
cd ai-vault-scrabble
.\.venv\Scripts\python.exe scripts/bench_search_wall.py --repeats 2 --json-out AI_Vault/experiments/M-75_bench_search_wall_d55ce37.json
```

## Median ms/decision (3 fixtures × 2 repeats)

| Backend | Median ms/decision |
| --- | --- |
| Python depth-2 union | **10118** |
| Rust depth-2 union | **3640** |

**Speedup (Python/Rust):** **2.78×** (dev build) → **11.9×** after `maturin develop --release` + per-candidate cross-mask precompute (`M-75_bench_search_wall_post_masks.json`) — **OQ-T1 micro gate PASS** (≥1.3×).

**Note:** Use `SCRABBLE_ENGINE=python` vs `rust`; values other than `rust` disable native search (default env is `rust`).

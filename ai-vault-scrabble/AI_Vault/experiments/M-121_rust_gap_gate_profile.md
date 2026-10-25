# M-121 — Rust path with `depth2_equity_gap_max=10.0` (EX-191 knob)

**Session:** S-RUNG13-RUST-COURT / M-121 (2026-10-23)  
**Git:** `4818b79` (dirty; rust extension rebuilt after M-120)  
**Frozen court:** EX-182 + **`search_depth2_equity_gap_max=10.0`**

## Commands (evidence)

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
.\.venv\Scripts\maturin develop -q   # if pulling M-120 rust changes

.\.venv\Scripts\python.exe scripts/profile_union_court_cap_hits.py ^
  --depth2-equity-gap-max 10.0 --self-play-decisions 24 ^
  --json-out AI_Vault/experiments/M-121_profile_union_cap_hits_gap10.json

python -m pytest --tb=line --override-ini addopts= -q
# → 366 passed, 1 skipped (2026-10-23)
```

## Rust eligibility (M-120 contract)

| Check | Result |
| --- | --- |
| `_rust_rollout_eligible()` with gap **10.0** + union pool | **true** (`code_audit` in JSON) |
| Fixture `search_path` | **3/3 rust** (`search_path_rust_fraction` **1.0**) |
| Self-play `rust_path_fraction` | **22/22** (game ended at 22 decisions) |

Gap gate runs **inside** `search_choose_depth2` (depth-1 fallback when top-2 equity gap **> 10**); Python path is not taken for EX-182 kwargs.

## Cap-hit @ 1200 ms (vs M-110 baseline)

| Context | M-110 (no gap gate) | M-121 (gap **10.0**) |
| --- | ---: | ---: |
| Self-play cap-hit fraction | **0.7083** (17/24) | **0.9091** (20/22) |
| Self-play equity-gated fraction | — | **0.0909** (2/22) |
| Fixtures one-shot cap-hit | **0.3333** (1/3) | **0.6667** (2/3) |

**Interpretation:** Tight-gap decisions skip full depth-2 trials (`depth2_equity_gated`); remaining decisions still hit the ms cap often. EX-191 SC-RUN is justified to measure strength impact, not assumed win.

## Artifacts

| File | Role |
| --- | --- |
| `M-121_profile_union_cap_hits_gap10.json` | Full profile rows + self-play aggregates |
| `scripts/profile_union_court_cap_hits.py` | `--depth2-equity-gap-max`, `--json-out` flags |

## Gate

- **Rust-gate checkpoint:** pytest exit 0; rust stays eligible with gap knob — **PASS**
- **Ready for EX-191 prereg** (seeds `20263521+` already in `benchmark-seeds.md`)

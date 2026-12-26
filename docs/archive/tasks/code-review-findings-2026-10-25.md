# Code review findings — 2026-10-25

Scope: full-repo quality pass (engine, Macondo, Rust bridge, harvest scripts, scrabble-gated-dev skill).  
Verification: `ai-vault-scrabble/.venv/Scripts/python.exe -m pytest --tb=line --override-ini addopts= -q` after fixes.

## Fixed in this session

| ID | Severity | Area | Issue | Fix |
| --- | --- | --- | --- | --- |
| R-01 | Critical | Native / pytest | Stale pip `scrabble_native` (5 symbols) caused 41 false `AttributeError` failures | `native_capability.py` + `conftest` collection skip; skill documents `.venv` + `maturin develop` |
| R-02 | Critical | M-99 harvest | `game_index` used loss-list ordinal → wrong `search_seat` vs panel (EX-196 loss at index 1 replayed as seat 0) | `loss_games_from_panel_json()`; m99/simming_loss_audit use panel `index` |
| R-03 | Required | M-99 | `_git_rev()` crashed without git | Match determinism harness try/except |
| R-04 | Required | Macondo agent | `ValueError`/`IndexError` from malformed bot lines crashed match | Broaden parse loop except |
| R-05 | Required | m140 fit | `< 0.05` chosen==reply gate always true on v2b; obscured intent | Explicit “v2b rows → leave knob” branch |
| R-06 | Required | M-99 | Harvest on stub native → opaque AttributeError | Pre-flight `extension_complete()` |
| R-07 | Required | pytest | `test_native_capability` failed on stub wheel | Skip when incomplete |
| R-08 | Required | simming_loss_audit | Same seat bug as M-99 | Panel index in replay loop |

## Documented / accepted (not changed)

| ID | Severity | Notes |
| --- | --- | --- |
| R-09 | Required | `macondo_reply.score` is our scorer, not Macondo’s — schema doc should treat as diagnostic only |
| R-10 | Optional | Deduped multi-panel loss lists (ex147) still lose panel index when same seed appears twice |
| R-11 | Optional | `COURT` dict in m99 not asserted equal to `ex182_search_agent` kwargs |
| R-12 | Optional | Macondo pass fallback still silent; consider logging when all candidates fail parse |
| R-13 | Known | M-147 determinism dual-run **FAIL** vs live simming (documented M-190); not a code regression |
| R-14 | Known | M-193 rust reply **HALT** — scope boundary, not open bug |

## Dependency / vulnerability pass (2026-10-25)

| Tool | Result | Action |
| --- | --- | --- |
| `pip-audit` (venv) | **PYSEC-2026-3721** on pip 26.1.2 | Upgraded pip **≥26.2.2**; pinned in `requirements-dev.txt` |
| `pip-audit` | pytest 9.1.1, maturin 1.15.0 — clean | No change (already latest on PyPI) |
| `cargo audit` | pyo3 **0.22.6** — RUSTSEC-2025-0020, RUSTSEC-2026-0177 | Upgraded **pyo3 0.29.3** + API migration (`game.rs`, `py_rng.rs`, `endgame.rs`); lockfile updated |
| Macondo `.tools/` | Prebuilt binary + Go source tree | Not pip/cargo-managed; update only via pinned Macondo release process |

Re-check after pulls:

```text
cd ai-vault-scrabble
.\.venv\Scripts\python.exe -m pip_audit
cd scrabble_native && cargo audit
```

## Doubt cycle (adversarial pass)

Single-model reviewer surfaced R-02 (confirmed with EX-196 JSON), R-01/R-07, Macondo parse gaps (R-04), m140 logic (R-05).  
Cross-model: skipped pending user choice (offer below).

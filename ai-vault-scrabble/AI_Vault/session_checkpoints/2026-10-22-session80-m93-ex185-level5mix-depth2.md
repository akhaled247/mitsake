# Session 80 — M-93 EX-185 depth-2 + level5_mix

**git:** `663343e` (dirty); **pytest:** `361 passed, 1 skipped` (`.venv`); **maturin:** `develop --release`

## Code

- `SearchAgent`: allow `level5_mix` + depth-2 (`legacy` utility); ply-1 reply uses mix in `_depth2_trial_value`.
- Rust depth-2 unchanged (Python path when `reply_eval≠max_score`).

## EX-185 SC-RUN

- **Mean spread (95% CI):** **+56.8** (**+23.8** to **+89.7**); 4–0–0; wall ~21 min.
- Gate: **`significant_win`** on 4g classifier; prereg **SC-RUN-only** — no rung-13 clear.
- Cap hits: **100%** decisions (Python depth-2 + mix cost).

```text
DONE|session80|M-93|EX-185|mean=+56.8|ci=+23.8,+89.7|gate=significant_win_4g|rung13=BLOCKED|next=M-94
```

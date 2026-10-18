# Session 54 — S3 complete (EX-049, rust depth-2, Quackle HALT)

**Date:** 2026-10-18  
**git:** `e619cded36b59a82ee01fdfc433e974980f55d6f` (dirty: S3 code + vault)

## Done

- **S3-1:** Bootstrap; P1 archive at `tasks/archive/p1-oss-todo-done.md`
- **S3-2 / S3-2b:** EX-049 prereg, seeds, `--experiment-id` on `ex043_macondo_panel.py`
- **S3-3:** EX-049 Macondo 40 games — mean **+47.0**, CI **[+21.0, +73.0]**; **D-049**
- **S3-4:** Quackle spike **HALT** — **D-S3-Q**
- **S3-5–S3-7:** Rust `search_choose_depth2`, agents eligibility, `test_rust_depth2_parity.py`; **D-S3-D2**
- **S3-8:** Registry, spec status, pytest gate

## Commands

```text
cd ai-vault-scrabble
.\.venv\Scripts\maturin develop --release
$env:SCRABBLE_ENGINE='rust'
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py --base-seed 20261901 --games 40 --experiment-id EX-049 --json-out AI_Vault/experiments/bench-external/EX-049_macondo_confirm_20261901_40games.json --overwrite
.\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q
```

## Gates

- pytest: **292 passed**, 1 skipped (~265 s)

`LOOP|status=DONE|initiative=S3-oss-harden|open_tasks=0|last_gate=PASS`

`DONE|S3-oss-harden|result=S3-MAC_PASS;S3-D2_mechanism;S3-Q_HALT|decision=D-049,D-S3-Q,D-S3-D2|tests=pytest_292_pass|artifacts=EX-049_*;S3-D2_*;bench-external/EX-049_*|next=EX-050_prereg_if_depth2_strength`

### Plain language summary

**mitsake** now has statistically firmer evidence against **Macondo HASTY**: 40 new games averaged **+47 points** with a confidence interval that stays positive even at the pessimistic end (**+21**). **Rust depth-2 search** is implemented and tested against Python for future experiments, but it is **not** turned on by default. **Quackle** was not benchmarked because there is no fair ENABLE setup in the repo yet.

### What you should do next

1. Treat **EX-049** as the Macondo confirmation reference alongside **EX-048**.
2. If you want depth-2 **strength**, preregister **EX-050** with SC-RUN gates (rust path should be cheaper than old Python depth-2).
3. For Quackle, write a fair-protocol spec before any `EX-###` panel.
4. Commit S3 code + vault when ready (tree was dirty at checkpoint).

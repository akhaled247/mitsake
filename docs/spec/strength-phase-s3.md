# Spec: Strength phase S3 — OSS hardening and next search lever

**Status:** Approved v1 (2026-10-18) — **S3 implementation complete** (session 54, 2026-10-18); see checkpoint `2026-10-18-session54-s3-complete.md`  
**Parent:** [`scrabble-strength-initiative.md`](scrabble-strength-initiative.md), [`strength-toward-sc2.md`](strength-toward-sc2.md)  
**Capability map:** [`CAPABILITY-MAP-strength-s3.md`](CAPABILITY-MAP-strength-s3.md)  
**Quality contract:** [`CONSTRAINTS.md`](../../CONSTRAINTS.md)

## Assumptions (confirm or correct)

1. **Macondo win stands:** EX-048 (+11.5 prefix, +24.1 main) is the baseline OSS story; S3 does not re-litigate EX-043/048 seeds.
2. **Champion kwargs** stay `champion-guarded-legacy-depth1` until a new adoption record.
3. **`SCRABBLE_ENGINE=rust`** remains default for strength and OSS panels (venv + `maturin develop` when native changes).
4. **Quackle** may lack a fair ENABLE panel on day one; the first deliverable can be install + protocol doc only.
5. **Depth-2** next step is **Rust implementation**, not another Python cap tweak (EX-047 failed SC-RUN and hurt probe Δspread).
6. **S2 spec** OSS-only-before-internal gate is **superseded for Macondo** by **D-048**; Quackle still follows prereg + fair-protocol rules before strength claims.

## Objective

Make **mitsake** OSS leadership **durable and broader**:

1. **Evidence:** Macondo HASTY — confirm positive mean spread on a **new** held-out block with preregistered sample size (target: 95% CI lower bound **> 0** on combined panel, or documented HALT).
2. **Breadth:** Add at least one **second OSS opponent** path (Quackle spike → optional prefix) or document blocker in vault.
3. **Headroom (optional engineering track):** Implement **Rust depth-2 rollout** so future `EX-###` paired studies are not dominated by Python rollout cost (mechanism + parity tests; strength match is a separate preregistered EX).

**Primary user:** project owner / future agents running vault-disciplined experiments.  
**Not a goal:** Tournament rating, CSW24, or marketing claims without artifacts.

## Commands

From `ai-vault-scrabble/` (Windows; use project venv):

```text
# Floor gate (every implementation slice)
.\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q

# Focused guards after seed/script changes
.\.venv\Scripts\python.exe -m pytest tests/test_bench_external.py tests/test_run_strength_panel.py -q --tb=line

# Macondo OSS panel (EX-043 harness; new EX id in prereg)
$env:SCRABBLE_ENGINE='rust'
.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py --base-seed <SEED> --games <N> ^
  --json-out AI_Vault/experiments/bench-external/<EX>_macondo_<SEED>_<N>games.json --overwrite

# CGP compat smoke (before new Macondo claim)
.\.venv\Scripts\python.exe scripts/validate_macondo_cgp_compat.py --seed 20261701

# Rust extension rebuild (after search-rust-depth2 code)
maturin develop --release
```

Quackle commands: **TBD in `oss-quackle` task** (spike output updates `docs/plan/benchmark-opponents.md`).

## Project structure

```text
docs/spec/strength-phase-s3.md          # This spec
docs/spec/CAPABILITY-MAP-strength-s3.md
docs/plan/benchmark-seeds.md            # New blocks per EX
docs/plan/benchmark-opponents.md        # Quackle / opponent pins
tasks/plan.md                           # S3 implementation plan
tasks/todo.md                           # S3 task checklist
ai-vault-scrabble/
  scrabble_native/src/search.rs         # depth-2 target (search-rust-depth2)
  scrabble_engine/agents.py             # eligibility for rust depth-2
  scripts/ex043_macondo_panel.py        # OSS Macondo (extend --experiment-id optional)
  scripts/ex049_*.py                    # EX-049 runner (TBD in prereg)
  tests/test_rust_search_parity.py      # extend for depth-2
  AI_Vault/experiments/                 # prereg, JSON, results md
  AI_Vault/experiments/bench-external/
```

## Code style

Match existing experiment runners (`ex047_depth2_cap_rust.py`): explicit `EX_ID`, seed validation via `validate_panel_seeds`, JSON artifacts with `git_revision`, no silent default promotion in `agents.py`.

## Testing strategy

| Concern | Level | Verify |
| --- | --- | --- |
| Seed guards, CLI | Unit | `test_bench_external.py`, `test_run_strength_panel.py`, per-EX test module |
| Rust depth-2 parity | Integration | Extend `test_rust_search_parity.py` / new `test_rust_depth2_parity.py` — Python vs Rust on fixtures |
| OSS strength | Panel | Prefix/main JSON + results md; no claim from unit tests alone |
| Floor | Suite | Full pytest before DONE / checkpoint |

## Boundaries

### Always

- Preregister before OSS or paired strength panels; register seeds in `benchmark-seeds.md`.
- One intervention per `EX-###`.
- Record `git HEAD`, wall time, lexicon, agent kwargs in JSON.
- Loop exit reports: plain summary + next steps per `tasks/loop-exit-report-template.md`.

### Ask first

- Champion **default** promotion.
- Raising **1200 s** SC-RUN ceiling in `CONSTRAINTS.md`.
- Importing OSS source into the repo.

### Never

- Weaken `CONSTRAINTS.md` or delete tests to pass gates.
- Rerun forbidden seeds (`docs/plan/benchmark-seeds.md`).
- Claim Quackle/Macondo win without `bench-external/` artifact.

## Success criteria

| ID | Criterion | Measurement |
| --- | --- | --- |
| **S3-MAC** | Macondo evidence hardened | **EX-049** prereg + panel: combined **N ≥ 30** new games, mean spread **> 0**, 95% CI lower **> 0** (or HALT with artifact) |
| **S3-Q** | Quackle path | Spike doc + smoke or prefix JSON; if blocked, `DECISION_LOG` row with blocker |
| **S3-D2** | Rust depth-2 mechanism | `rollout_depth=2` chooses moves on rust path; parity tests green; **no** strength claim until separate `EX-###` |
| **S3-GATE** | Engineering | `pytest` exit 0; no constraint weakening |

## Open questions (defaults for planning)

1. **EX-049 sample size:** Default **40 games** single arm vs Macondo (`base_seed` **20261901**), vs **20+20** extension — plan uses **40** for CI power unless owner prefers cheaper **30** pooled with EX-048 (not recommended; reuse seeds forbidden).
2. **Quackle lexicon:** Default spike uses upstream ENABLE-fair investigation; **no** strength claim until lexicon parity documented.
3. **Rust depth-2 in S3:** Default **included** as engineering module **S3-D2**; strength evaluation deferred to **EX-050** after mechanism lands.
4. **Update `strength-toward-sc2.md`:** After S3 spec approval, add v2 addendum pointing to EX-048 + this spec (task in plan).

## Approval

- [x] Owner approved 2026-10-18 (in-thread). Implementation completed 2026-10-18 (autonomous S3 loop).

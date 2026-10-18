# Spec: Six-month strength initiative

**Status:** Draft v1 (2026-10-16)  
**Intent:** [`intent/scrabble-ai.md`](../intent/scrabble-ai.md)  
**Codebase:** `ai-vault-scrabble/` (`scrabble_engine`, `AI_Vault`, `web/`)

## Assumptions (correct if silent)

1. **Primary development** stays in `ai-vault-scrabble/` on Python 3.11+; native wheel optional via `SCRABBLE_NATIVE=1`.
2. **Lexicon today** is ENABLE; **CSW/tournament lexicon** is added only when needed for fair **human** or **OSS** comparisons (not vendored by default).
3. **Human “top tier”** is measured via agreed **external benchmarks** (bot-vs-bot panels, published engines, human game corpora / expert review) — not a single ad-hoc casual game.
4. **UI** remains localhost play + analyze; no mobile/SaaS.
5. **Quackle/Macondo** may be installed **externally** for matches; no code import from those trees.

## Capability map

| Module id | Responsibility | Depends on |
| --- | --- | --- |
| `bench-harness` | Reproducible match panels, seeds, JSON reports, OSS opponent hooks | — |
| `baseline-gap` | Close Search vs Heuristic gap on ENABLE (current champion) | `bench-harness` |
| `reply-and-search` | Reply model, rollout, sampling — strength mechanisms | `baseline-gap`, `bench-harness` |
| `lexicon-fairness` | CSW path, attribution, lexicon switch for benchmark runs | `bench-harness` |
| `human-track` | Human-relevant eval: stronger panels, expert spot checks, calibration metrics | `reply-and-search`, `lexicon-fairness` |
| `local-ui` | Play/analyze sufficient to debug positions | — |
| `governance` | When to prereg vs fast-path adopt; artifact naming | `bench-harness` |

**Build order:** `bench-harness` → `baseline-gap` → `reply-and-search` ∥ `local-ui` → `lexicon-fairness` → `human-track`; `governance` runs throughout.

## Objective

Deliver **measurable playing strength** on a six-month clock. **North star:** mitsake is the **strongest open-source Scrabble engine** on pinned external opponents (Macondo ladder → simming → elite), measured with artifact-backed panels — analogous to **Stockfish** in chess engines.

1. **Primary:** **Beat the strongest Macondo bots** the harness can drive (see [`strength-phase-s4-macondo-ladder.md`](strength-phase-s4-macondo-ladder.md), [`tasks/plan.md`](../../tasks/plan.md)). Paired **depth-2 vs depth-1** on the **same** opponent/seeds decides default search depth for external play.
2. **Guardrail:** `HeuristicAgent` held-out panels catch regressions and utility bugs; **not** the promotion court for “best engine.”
3. **Horizon (6 months):** **Credible progress toward elite human play** once engine-vs-engine leadership is established on the ladder.

**User:** Owner running local benchmarks and vault-backed experiments.

## Commands

From `ai-vault-scrabble/`:

```text
# Tests (full suite)
python -m pytest --tb=line --override-ini addopts= -q

# Native parity
set SCRABBLE_NATIVE=1
python -m pytest --tb=line --override-ini addopts= -q

# Local UI
python -m scrabble_engine.web_server

# Strength panel (champion reproduce)
python -m scrabble_engine.match_eval --agent-a search --agent-b heuristic --games 40 --seed 20261010 --json-out match_report.json

# Self-play / analyze
python -m scrabble_engine selfplay --games 20 --seed 20261010 --agent-a search --agent-b heuristic
python -m scrabble_engine analyze --game game.json --candidates 6 --trials 4
```

New work should add **documented** commands or scripts under `scripts/` for OSS external benchmarks (e.g. wrapper that logs seed, lexicon, wall time, spread).

## Project structure (relevant)

```text
ai-vault-scrabble/
  scrabble_engine/     # Engine, agents, match_eval, web_server
  tests/               # pytest
  scripts/             # Experiment runners (EX-###)
  AI_Vault/            # Prereg, decisions, champion registry
  web/                 # Static play/analyze UI
  lexicons/            # ENABLE (CSW TBD)
docs/
  intent/              # Confirmed intent
  spec/                # This file
  plan/                # Six-month roadmap
```

## Testing strategy

| Concern | Level | Where |
| --- | --- | --- |
| Rules, movegen, agents | Unit/integration | `tests/` |
| Web static/API | Integration | `tests/test_web_api.py` |
| Strength claims | **Match panels** + JSON artifacts | `match_eval`, `scripts/`, `AI_Vault/experiments/` |
| Fast iteration | **Prefix panels** (documented N) | Same; label as non-adoption in vault |

**Coverage:** No new global coverage target; every strength claim must cite **command + artifact path + seed list**.

## Boundaries

### Always do

- Record seeds, git `HEAD`, and agent config in match JSON.
- Update `CHAMPION_REGISTRY.md` and `DECISION_LOG.md` on **default** promotion.
- Run pytest before merging engine changes.

### Ask first

- Changing default `SearchAgent` parameters without a decision record.
- Vendoring CSW or other licensed word lists.
- Raising combined match wall-time ceilings after seeing a slow run (existing vault rule).

### Never do

- Import Quackle/Macondo source into the repo.
- Ship mobile/SaaS/WESPA TD features under this initiative.
- Claim “beats humans” from ENABLE-only panels without disclosure.

## Success criteria (initiative)

| ID | Criterion | Measurement |
| --- | --- | --- |
| SC-1 | Search beats heuristic on **held-out** ENABLE panel | `match_eval`, CI lower > 0, ~+8 spread (adoption bar) |
| SC-2 | **OSS benchmark** win on agreed panel | Documented opponent version + seeds + mean spread |
| SC-3 | **Human track** artifact | e.g. CSW panel, expert spot-check set, or published human sim — defined in plan M4+ |
| SC-4 | No scope creep | No TD/mobile/SaaS; UI stays local |

## Fast path vs prereg (governance)

| Change type | Default process | Fast path (owner-approved) |
| --- | --- | --- |
| Champion default promotion | New `EX-###` prereg + full panel | Only after SC-1 bar **or** documented “significant” prefix (effect size + owner sign-off in `DECISION_LOG`) |
| Mechanism probe | Script + unit tests | Same day; no match claim |
| Reply model / depth / sampling | Prereg for 40-game claim | 4–10 game prefix allowed to **kill** bad ideas; adopt only with SC-1 or SC-2 |

**Significant improvement (operational):** Mean paired spread improvement **≥ 5 points** on a **≥ 10-game** held-out prefix **and** at least one mechanism explanation (not rank noise only). Owner can lower threshold in `DECISION_LOG` once per phase.

## Out of scope

See intent doc: WESPA TD, mobile, SaaS, wholesale OSS import (external test only).

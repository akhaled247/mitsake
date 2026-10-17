# External opponent benchmarks

Open-source engines are **opponents and test harnesses only** — no importing Quackle, Macondo, or BestBot source into this repo.

## Pinned references (P2.1 / EX-042)

| Opponent | Version / commit | Lexicon (target) | Status |
| --- | --- | --- | --- |
| Macondo | `14c080b57608` / runtime **v0.13.8** | **enable1** (`ENABLE1.kwg` from repo `enable1.txt`) | EX-042 prefix **−3.6** (unfair CGP); EX-043 fair CGP prefix **−4.9** (**REJECT**) |
| Quackle | `35e11bb21a3b` (2026-10-13; vault review) | ENABLE-fair TBD (Collins/NASPA binaries in tree) | Not run |

Owner may substitute a **release tag** built from the Macondo commit above; record the tag string in artifact JSON `opponent_version`.

## Protocol notes

- Record opponent version, lexicon, clock/limit settings, and seed or game file mapping.
- Results JSON lives under `ai-vault-scrabble/AI_Vault/experiments/bench-external/`.
- Compare only after internal held-out baseline exists (`BENCH-champion_vs_heuristic_*` on seeds in [`benchmark-seeds.md`](benchmark-seeds.md)).

## Internal reference

Until external runs exist, the reference opponent for adoption is **`heuristic`** on the held-out panel (`base_seed=20261601`, 40 games).

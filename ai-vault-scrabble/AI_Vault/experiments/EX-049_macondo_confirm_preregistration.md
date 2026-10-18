# EX-049 — Macondo HASTY confirmation panel (rust champion)

Status: **preregistered** before main run.

## Hypothesis

EX-048 showed positive mean spread on prefix (+11.5) and main (+24.1) but **wide** 95% CIs (lower bounds below 0). A single **40-game** held-out block should tighten evidence for **S3-MAC**: mean spread **> 0** and 95% CI lower **> 0**, or documented **HALT**.

No `SearchAgent` kwargs change — same champion as EX-048 (`SCRABBLE_ENGINE=rust`, depth 1, legacy, 6×4).

## Protocol

EX-043 CGP bot-format; Macondo v0.13.8; ENABLE1; HASTY gen rank 1.

## Seeds

| `base_seed` | `games` | Game seeds |
| --- | --- | --- |
| `20261901` | 40 | `20261901` … `20261940` |

Registered in `docs/plan/benchmark-seeds.md`.

## Success (S3-MAC)

| Outcome | Rule |
| --- | --- |
| **PASS** | Mean spread **> 0** and 95% CI lower bound **> 0** on the 40-game panel |
| **HALT** | Mean ≤ 0 or CI lower ≤ 0 — record artifact + `DECISION_LOG` **D-049**; no seed cherry-pick |

## Non-goals

- Champion default promotion (no code change).
- Quackle or heuristic panels.
- Depth-2 or reply-model interventions.

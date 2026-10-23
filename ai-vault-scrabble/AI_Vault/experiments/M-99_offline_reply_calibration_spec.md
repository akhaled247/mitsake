# M-99 — Offline reply calibration spec (no champion change)

**Session J** — research plan only; no panels in this slice.

## Goal

Reduce depth-2 **cap-hit** mass and reply-model bias (see **EX-185** mechanism) by calibrating opponent-reply statistics **offline**, then validating on held-out simming seeds — without promoting a court to champion.

## Trace harvest

1. **Source games:** EX-184 main losses + future simming panels (`loss_seeds_from_panel_json` pattern in `scripts/simming_loss_audit.py`).
2. **Per search turn:** capture public view, our ranked candidate set (union pool), Macondo CGP reply move, and optional `search_diagnostics` (`depth2_cap_hit_fraction`, `depth2_equity_gated` when applicable).
3. **Storage:** append-only JSONL under `AI_Vault/experiments/traces/` (new files per harvest batch; gitignore large blobs if needed).
4. **Volume target (phase 1):** ≥ 4 loss games × 6 positions (align with **M-101** audit scale).

## Held-out seeds

- Never train/tune on seeds used in the same `EX-###` panel block (`benchmark-seeds.md` row).
- **Calibration fit:** `20263421`–`20263430` (EX-184 block) — exploratory only.
- **Validation:** next registered block (`20263481+` or later) after prereg — same court kwargs as fit block unless one knob is declared.

## Fictitious-play scope

- **In scope:** estimate empirical distribution of Macondo reply scores/equities conditional on (bucketed) board features + our top-k equity gap; compare to current `max_score` / `level5_mix` reply paths.
- **Out of scope:** changing Macondo bot code; multi-knob court fishing; adopting **EX-185** Python path without owner gate (**M-103** / **EX-189**).

## Links to prior work

| Artifact | Use |
| --- | --- |
| **M-94** `simming_loss_audit_results.md` | L1 movegen mostly aligned on losses — calibration targets **reply / rollout**, not wholesale gen failure |
| **EX-185** SC-RUN | **100%** depth-2 cap hits under `level5_mix` — primary motivation for selective depth-1 fallback (**M-95**) and offline reply stats |
| **M-95** equity-gap gate | Online heuristic; offline spec may learn thresholds or mixture weights vs fixed `depth2_equity_gap_max` |

## Success criteria (future `EX-###`)

- Preregister one knob (e.g. reply mixture weights or gap threshold) + SC-RUN on fresh seeds.
- Report **mean spread (95% CI)**; label ambiguous unless `significant_win` on confirm panel per `CONSTRAINTS.md`.

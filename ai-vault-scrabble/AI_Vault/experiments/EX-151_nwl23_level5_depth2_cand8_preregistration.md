# EX-151 — depth-2 @ 1200 ms + **candidates=8** (panel court)

**Preregistered:** 2026-10-18 (session 72)

## Rationale

EX-148 depth-2 (no floor) prefix **+60.1** (ambiguous); EX-144 `candidates=8` under equity-static prefix **+48.9** (ambiguous). **Game theory:** widen pure-strategy support before 2-ply evaluation (more moves enter the minimax over sampled opponent racks).

## Court package (panel-only)

| Parameter | Value |
| --- | --- |
| `search_rollout_depth` | 2 |
| `search_rollout_depth_ms_cap` | 1200 |
| `search_equity_lead_floor` | omitted |
| `search_candidates` | **8** |
| trials / pool / reply | 4 / equity / max_score + legacy |
| Backend | rust |

## Seeds

SC-RUN `20263091`–`20263094`; prefix `20263091`–`20263100` (10g).

## Gates

S4 `classify_prefix_panel`; report **mean spread (95% CI)**.

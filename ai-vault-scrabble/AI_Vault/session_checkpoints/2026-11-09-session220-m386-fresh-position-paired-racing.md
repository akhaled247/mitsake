# Session 220 — M-386 fresh-position paired racing (2026-11-09)

## Verified mission state

- Initiative `NWL23-MACONDO-ELITE`, phase `S-BELIEF-SEARCH-CORE`.
- Rung 13 remains blocked; EX-182 is still the formal promotion court. Champion and production defaults unchanged.
- M-381 conditional confirm `20266799-20266818` remains retired. M-386 observation seeds `20266819-20266858` are consumed. Next fresh seed is `20266859`.
- No commit/push or promotion action.

## M-386 registered outcome

M-386 was preregistered before implementation and collection. It acquired 40 serial balanced-seat games against unchanged M-357 `macondo-simming`; M-310 passed 40/40 games, 477 unseen-multiset checks, zero exclusions/privacy violations. The M-386 filter selected 40 fresh earliest eligible public roots, one/game. All completed with no timeout; all four allocation methods used exactly 96 candidate-world calls/root and evaluated 256 new shared holdout worlds/root. Summed analysis time: 3,417.8 seconds, under the 3-hour cap.

Primary paired-sequential minus independent-uniform mean regret: `−3.196029` points, root-bootstrap 95% CI `[−4.957106, −1.533854]`, 10,000 resamples, seed `3860001`. Frozen gate (`mean <= -2`, upper CI `< 0`) passed.

| Method | Mean regret | Oracle match | Mean time/root |
| --- | ---: | ---: | ---: |
| Independent uniform | 4.408 | 42.5% | 2.383s |
| Paired uniform | 2.409 | 62.5% | 2.336s |
| Independent sequential | 2.719 | 57.5% | 2.348s |
| Paired sequential | 1.212 | 70.0% | 2.271s |

This confirms fresh-position move identification, not game strength. The M-380 live five-game screen had an adverse −57.6 spread delta and failed its continuation gate. M-386's fixed-world native bridge hardcodes `legal_state`; M-380's live settings used `legacy`. This is a concrete mismatch to investigate before repeating an online panel. No outcome or hidden-rack values from the M-386 panel were used by the selector or regret calculation.

## Artifacts

- Preregistration: `experiments/M-386_fresh_position_paired_racing_preregistration.md/.json`
- Freeze: `experiments/M-386_implementation_freeze.json`
- Observation panel and trace: `experiments/bench-external/M-386_observation_20266819_40games.json`, `experiments/traces/M-386_observation_20266819.jsonl`
- M-310 audit: `experiments/M-310_live_data_audit_20266819_M386.json`
- Root result/progress: `experiments/M-386_fresh_position_paired_racing_results.json` and adjacent `.progress.jsonl`
- Analysis/hash manifest and report: `experiments/M-386_fresh_position_paired_racing_analysis.json`, `experiments/M-386_fresh_position_paired_racing_results.md`

## Next action: M-387

Run a preregistered same-state 2×4 evaluator/allocator diagnostic on M-386 public roots. Compare `legacy` and `legal_state` transitions under independent/paired uniform and independent/paired sequential selection, each with 96 calls/root and distinct discovery/holdout streams. Primary contrast: paired sequential minus independent uniform regret under `legacy`, preserving the −2 and upper-CI gate. Other contrasts descriptive. No game outcomes or hidden racks; no seeds needed. If the paired signal fails under `legacy`, investigate the online performance gap before any new match screen.

Keep champion, defaults, and EX-182 unchanged.

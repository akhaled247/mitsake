# M816 preregistration: fresh bagless decisions against Macondo endgame policy

**Primary family:** Search structure and endgame solving. **Status:** preregistered diagnostic; no official seed, match, promotion, or cloud lexicon transfer. **Scope:** local Windows only. Uses the repository's already-local NWL23 files and pinned Macondo v0.13.9 context-bound helper. No network is needed for collection/evaluation.

## Motivation and hypothesis

M808/M809 integrate M807's common-depth alpha-beta with greedy leaf completion for empty-bag states with 7-14 combined rack tiles. It passed integration checks but has no strength evidence; M807's chosen moves differed from its depth-2 control on 6/8 positions and had no independent opponent reference. Pinned Macondo v0.13.9's `SIMMING_BOT` routes bag-empty states with at most seven unseen tiles to its negamax endgame solver (`ai/bot/elite.go:35-84,121-164`). Its depth is `unseen + own rack - 1` with a greedy completion at the leaf, so it is a strong independent search-policy comparator, not a mathematically exact oracle.

Hypothesis: on fresh, naturally reached late bagless states with 7-10 total rack tiles, the M808/M809 route agrees with Macondo SIMMING endgame choices more often than Mitsake's default depth-2 route. The planned mechanism is deeper shared-horizon adversarial continuation; this experiment does not establish general competitive strength.

## Frozen design

- Capture one state per game from at most 20 fresh local seeds `8160101-8160120`, stopping at exactly eight states. Use the M807 bagless-position generation procedure: Mitsake `GreedyAgent`, with its single-tile steering while 2-20 tiles remain if legal single-tile plays exist, otherwise greedy choice. Capture the first nonterminal bag-empty position with 7-10 combined rack tiles from each game. Do not reuse M807 seeds or official benchmark seeds. If fewer than eight positions are found in the frozen seed range/time cap, stop as a feasibility shortfall; do not extend the range after seeing results.
- On each same state, run default `SearchAgent` control and opt-in treatment with identical configuration: 12 candidates, 16 trials, depth 2, 6,000 ms decision cap, `equity_score_union`; treatment alone sets `bagless_horizon_endgame=True`. Fixed per-position Mitsake seed. Require returned moves to apply legally and preserve tile invariants.
- Export the complete local state to CGP with the actual opponent rack shown. Invoke local pinned `macondo-cgp-bot-v0.13.9-context-bound.exe` once per state as `SIMMING_BOT`, with `MACONDO_DIR=.tools/macondo-v0.13.9`, a 15-second decision limit and 20-second outer timeout. Require the source-identified bagless endgame route (`unseen <= 7`) and parse/apply its returned action legally. A timeout/error is recorded as missing comparator data, not retried.
- Primary descriptive outcome: paired action agreement with the Macondo decision (treatment versus control), exact action identity including placement coordinates and blank use. Also record disagreements, treatment horizon depth/nodes/fallback, each decision's wall/CPU, Macondo process CPU/wall, game seed/turn, rack counts and board tile count. No p-values or strength claims; eight positions are a development diagnostic.
- Expected informative outcomes: more treatment than control agreements supports the local endgame-alignment mechanism; fewer argues against it; a tie or insufficient Macondo completions is inconclusive. Any result is limited to this 7-10-tile state distribution and the pinned Macondo endgame policy.
- Stop before reading results if hashes/config/helper/data path do not match, any position is not bag-empty or outside the frozen tile band, or a returned move is illegal. No arm is promoted based on this study.

## Resource, provenance, and rights

Capture limit 300 seconds; 20 games maximum. Macondo limit 15 seconds per state, outer timeout 20 seconds. All NWL23 and Macondo data remain on the local Windows host and are not uploaded. The public NASPA licensing and M815 rights audit do not resolve Colab use; this local diagnostic does not change that unresolved cloud gate. Fresh local seeds are diagnostic-only and distinct from the still-unreserved official seed 20297485. Preserve champion and production defaults.

## Reproduction and implementation

Runner: `mitsake/scripts/m816_bagless_endgame_oracle_diagnostic.py`; from repository root run `mitsake/.venv/Scripts/python.exe mitsake/scripts/m816_bagless_endgame_oracle_diagnostic.py --preflight`, then the same command without `--preflight`. Frozen positions, source/data hashes, output, and Macondo helper telemetry are written once under `ai-vault-scrabble/AI_Vault/external_runs/M816/`.

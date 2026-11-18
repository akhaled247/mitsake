# M689 disposition and M690 continuation checkpoint

## Mission and communication

Continue the open-ended Mitsake research mission. Owner requests no routine chat updates; repository logs/checkpoints are the durable record. Preserve dirty work; do not commit, push, reset, clean, or modify production defaults/champion without the applicable gate. No subagents or external model calls.

## Authoritative status

- Global champion/default remains guarded legacy Rust depth-1 6x4. No M688/M689 competitive match was run; there is no new strength evidence.
- Current family route: M688 Search was substantive streak 2. M689 Root candidate generation/action support reset the streak to 1. M690 is selected from a three-family slate as Compute allocation, root best-arm identification.
- M683 public-information MCTS remains strategically unadjudicated; M688 failed local runtime feasibility. No EX-182 or ladder authorization resulted.
- M689 local seed block 6890001-6890040 is retired; no Macondo seeds were reserved/used.

## M689 verified results

- Initial Tier1 run failed solely because a test compared full `Move` metadata, while native moves omit `words`. Correction-only amendment compares placement keys; retry passed **16/16**. Keep both immutable records.
- Native static-equity top-four/top-eight parity: **24/24** checks on 12 fresh states. All treatment moves were legal.
- Runtime preflight: 12 states (four opening, four midgame, four low-bag) sourced from 6890001. Treatment median 984.326ms, p95/max 1,097.055ms; control median 1,001.087ms. Median paired latency ratio 0.976289. Treatment median completed simulations 17 vs control 11.5. Registered treatment p95<=1,000ms and ratio<=0.70 both failed. Treatment stayed within 1,200ms. No choices/scores/rewards were persisted.
- Harness deviation: its `all_calls_within_1200ms` also required control calls below 1,200ms, though that is not a registered control criterion. One control call took 1,265.752ms. This did not change disposition because two registered treatment criteria failed independently. Do not rerun the one-shot runtime cohort.
- Keep candidate opt-in/unpromoted. Do not retune top-K, widening, or clocks against these states.

## Artifact locations

- M689 prereg: `experiments/M-689_native_topk_progressive_support_preregistration.md`
- Correction amendment: `experiments/M-689_tier1_retry1_amendment.md`
- Initial Tier1 FAIL: `experiments/M-689_tier1_results.json`, `experiments/M-689_tier1_pytest.log`
- Tier1 retry PASS 16/16: `experiments/M-689_tier1_retry1_results.json`, `experiments/M-689_tier1_retry1_pytest.log`
- Implementation freeze hash: `6bfefb2d9aa45fc04b6bdc5e686fa676356900e31c43d1413bb1e87718058389`
- Runtime: `experiments/M-689_support_runtime_preflight.json`
- Retrospective native-extension freeze audit: `experiments/M-689_implementation_freeze_amendment01.md`. Original freeze omitted the loaded `.pyd`; its current filesystem timestamp conflicts with the service clock, so runtime binary identity is not proven. Keep runtime data as observed but not fully binary-reproducible; no rerun.
- Disposition: `experiments/M-689_disposition.md` and `.json`
- Three-family slate: `experiments/M-689_post_disposition_research_slate.md`
- Implementation: `mitsake/scrabble_engine/m689_support_search.py`; test/runner `mitsake/tests/test_m689_progressive_support.py`, `mitsake/scripts/m689_support_preflight.py`

## Next action

M690's frozen preregistration and amendments are recorded in `experiments/M-690_paired_scenario_successive_halving_preregistration.md`. Tier 1 passed 15/15. The one-shot source/native freeze SHA is `a0c494e7c1bf25e8031818027e215f5c781fae4b84a4f88f29f13ba0085c8834`; it includes the loaded `.pyd` SHA `c177a760de1ef942af51d2299ac4f5087d906e646afa82c4325f1bc464b16a8b`, and direct verification passed. Local pilot seeds 6901101-6901300 are now reserved in `docs/plan/benchmark-seeds.md`; no source frame has been invoked yet. Next collect pilot once, then run the 12-root Tier 2 watchdog once (30s/root, 20m total; >=10/12 stable references). Development and heldout remain unreserved until pilot PASS. Readiness record: `experiments/M-690_tier1_freeze_and_pilot_reservation.md`. No M689 roots are reused. M682 exact-oracle timeout remains the reason this test uses shallow rollout proxies; no exact-value or BAI-guarantee claim.

## Reproduction

From `C:\GitHub\scrabble\mitsake`:

```powershell
.\.venv\Scripts\python.exe -m pytest --override-ini addopts= -q tests/test_m683_information_mcts.py tests/test_m683_runtime.py tests/test_m688_public_search.py tests/test_m689_progressive_support.py
.\.venv\Scripts\python.exe scripts\m689_support_preflight.py
```

The first command is the correction retry. The second is one-shot and its output artifact already exists; do not rerun. No M689 runtime test should be repeated.

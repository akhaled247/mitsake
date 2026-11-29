# M857 continuation checkpoint

## Verified state
- M794 is still the latest valid competitive screen; no promotion or champion/default change.
- M857 is a Tier-1 synthetic mechanism pass only. Twenty focused tests passed in 1.475s with exit 0 under the 30s parent cap. The independent threshold-form oracle agreed; lead/trail, tau=.30 fractional mass, common shift, and duplicate/tie cases passed.
- Frozen SHA-256 source/test/prereg hashes are in `experiments/M-857_source_freeze.json`; post-run audit found all unchanged. Raw test output is `experiments/M-857_children/tier1_stdout.txt`.
- No NWL23 game data, seeds, Macondo, cloud, production integration, or strength result.
- M854 captured positions remain quarantined and must not be inspected or reused.

## Candidate implementation
- Isolated utility: `mitsake/scrabble_engine/m857_tail_utility.py`.
- Focused cases: `mitsake/tests/test_m857_tail_utility.py`.
- Do not change these sources while claiming M857's frozen result. Any correction needs a new source freeze and explicit amendment/new experiment.

## Next experiment
M858 should test transfer on fresh local reachable positions using paired equal-compute hidden-rack/draw scenarios. Before data collection, settle and preregister: a tractable legal continuation horizon with measurable spread outcomes; fixed treatment and mean-spread control; tail fraction/direction; candidate actions and common-world construction; development/held-out split; minimum effect/falsification criteria; integrity and wall caps. Report expected spread and W/D/L separately. No Macondo/official seeds/cloud; no production defaults.

## Reproduction
`cd mitsake; .venv/Scripts/python.exe -m pytest -q tests/test_m857_tail_utility.py`
## Superseding selection correction

The earlier suggested M858 Scrabble transfer is canceled. Source audit established that the tested risk-direction mechanism duplicates native `margin_cvar25` and M630/M631. Treat the above only as isolated arithmetic validation. Next action is a new M858 three-family slate with explicit code-symbol and prior-art audits. See `experiments/M-857_selection_correction01.md`.
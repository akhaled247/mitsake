# Session 244 checkpoint — M-415 TTP inconclusive

## Verified state

- M-414 rejected independent-start KG: regret delta +2.7103, game-cluster bootstrap 95% [+1.2811,+4.2142]. See Session 243.
- M-415 completed 30 roots on seeds 20267155–20267164. M-310 passed 10/10 games; all five methods used 96 calls/root and 128 shared holdout worlds/root; all roots stayed within 240 seconds.
- Primary TTP minus paired-sequential holdout regret was +0.3504, game-cluster bootstrap 95% [−1.5787,+2.1525]. The registered improvement gate failed and the interval is inconclusive. This is move-identification evidence, not playing-strength evidence.
- Panel context: 2 wins/8 losses, mean spread −33.6. It was not used for the allocator result.
- M-415 seed block is spent; next fresh seed is 20267165. Champion/default/EX-182 remain unchanged.
- M-415 analysis manifest records frozen input hashes and all 30 roots. Runner: `mitsake/scripts/m415_top_two_probability_sampling.py`.

## Paradigm-shift investigation

Repeated allocator variants have not produced a reliable transferable gain; M-274/EX-260 also records an adverse UCB-V treatment. Do not start the previously routed distribution-free LUCB experiment unchanged. M303's learned spatial evaluator lead deserves a data-first audit, following the 2026 report that spatial next-move occupancy targets were its largest reported gain. The report is an author claim, not independently reproduced evidence; no source code or weights were copied.

Executed `mitsake/scripts/m303_m300_spatial_data_audit.py`. It reads only M-300 training and validation traces/manifests; it does not open M-300 test data or fit a model. Results are in `experiments/M-303_M300_spatial_target_data_audit.json`:

- Training: 19 complete game groups, 223 decisions; 925 chosen-move placement cells reconstruct exactly; 204 consecutive own-turn pairs yield monotone board transitions and 850 opponent-added cells. One teacher action was out of the candidate pool; zero in-pool identity mismatches.
- Validation: 8 complete game groups, 101 decisions; 392 chosen-move placement cells reconstruct exactly; 90 transitions yield 353 opponent-added cells. Five terminal teacher actions were out of pool; zero in-pool identity mismatches.
- Every decision row joins to a complete-game final spread. This is a repeated, opponent-specific terminal label, not independent state-value data.
- The available corpus is enough to prototype and validate label construction, but far too small to establish competitive strength or support a large transformer claim. The terminal outcomes and spatial labels are weak proxies with strong within-game dependence.

## Next action

M-416 completed that one-shot check. The frozen compact logistic spatial head had game-macro Brier delta +0.0000260 versus constant prevalence, with game-cluster bootstrap 95% [−0.0001209,+0.0001678]. The gate failed; three validation games favored the head and five favored baseline. This tiny, low-capacity study does not falsify the broader large-data transformer hypothesis. Do not tune on these validation groups or open M-301 test.

M-300 manifests show collection elapsed time of 1.086h for 19 training games (205.8s/game) and 0.239h for 8 validation games (107.5s/game); these are small-cohort measurements, not a guaranteed rate. At the conservative training rate, a 60/15/15 game train/validation/test split would take about 5.15h of collection, before setup/audit/model work, within the historical 8h task cap but with limited headroom. At M-300's observed 11.7 decisions/game, it would yield roughly 1,050 decisions, still far below the source report's 36M-position scale. Next assess whether that modest data expansion has enough expected information value; if proceeding, preregister fresh seeds and batch/watchdog limits before collection. Keep the new test cohort sealed. No strength panel or production integration.

M-416 artifacts: `experiments/M-416_spatial_occupancy_signal_preregistration.md`, `M-416_implementation_freeze.json`, `M-416_spatial_occupancy_signal_results.json`, `M-416_spatial_occupancy_signal_results.md`, and `mitsake/scripts/m416_spatial_occupancy_signal.py`.

## Reproduction

From repository root: `\.\mitsake\.venv\Scripts\python.exe mitsake\scripts\m303_m300_spatial_data_audit.py`

M-301 replacement test remains sealed. No commit or push.

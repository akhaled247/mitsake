# M663 results: bounded opponent-policy uncertainty on legal Scrabble states

**Date:** 2026-11-15. **Status:** integrity and runtime passed; preregistered transfer gates failed. No competitive strength inference.

## Integrity and frozen execution

The source/test freeze preceded collection. The collector generated **32 legal NWL23 public midgame states from 32 distinct fresh local self-play games** in 22.63s, meeting the 24-game minimum. The source/cohort freeze passed. Four focused M663 tests passed before freezing. All roots came from the frozen legal E4+S8 set, and the candidate IDs regenerated exactly during scoring.

The 3-world training phase completed all 32 payoff matrices in 48.57s. Nominal and TV-robust choices were serialized and hashed before opening held-out worlds. Six independent held-out opponent-rack worlds per state completed in 92.98s. Total scoring plus analysis was **142.08s**, below 1,800s. The data were local self-play only; no Macondo outcomes, labels, or external seeds were read. The measured environment lacked the NWL23 KLV2 artifact, so the frozen engine's handcrafted `TILE_LEAVE` fallback was used, as recorded in the source freeze.

## Preregistered results

- The robust and nominal choices differed on **1/32 states (3.125%)**, below the 10% mechanism gate.
- Held-out robust-value difference, robust-selected minus nominal-selected: mean **+0.162 points**, game-bootstrap 95% percentile CI **[0.000, +0.487]**. This misses the +1.0 point and positive-lower-bound gate.
- Held-out nominal-value difference: mean **+0.165 points**, 95% CI **[0.000, +0.494]**; the registered non-crushing guardrail passed.
- Cohort and runtime gates passed. The overall advancement gate failed.

## Interpretation

The frozen `delta=0.10` rule rarely changed a root choice in this legal-state regime, and the held-out decision-value signal was small and statistically inconclusive. Under the preregistered rule, the useful-transfer candidate is rejected for this one-reply proxy/model portfolio. This does not falsify distributionally robust decision-making generally: the three equally weighted reply models and the handcrafted leave value are approximations, and the radius was not calibrated for Macondo. Do not increase `delta`, change the model support, or retune on these 32 states. Do not integrate into SearchAgent or run a strength panel for this candidate.

## Disposition and next route

M662/M663 constitute two consecutive substantive experiments in Opponent action/reply policy. The next substantive hypothesis must use a different primary family and be selected from a new three-family slate. M660 remains blocked before execution; this local experiment did not establish Colab recovery. No default, champion, official EX-182 court, or seed rule changed.

## Reproduction and artifacts

From `mitsake/`:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_m663_tv_robust_legal_state.py --tb=line --override-ini addopts= -q
.\.venv\Scripts\python.exe scripts\m663_tv_robust_legal_state.py source-freeze
.\.venv\Scripts\python.exe scripts\m663_tv_robust_legal_state.py collect
.\.venv\Scripts\python.exe scripts\m663_tv_robust_legal_state.py cohort-freeze
.\.venv\Scripts\python.exe scripts\m663_tv_robust_legal_state.py train
.\.venv\Scripts\python.exe scripts\m663_tv_robust_legal_state.py seal
.\.venv\Scripts\python.exe scripts\m663_tv_robust_legal_state.py heldout
.\.venv\Scripts\python.exe scripts\m663_tv_robust_legal_state.py analyze
```

Important artifact hashes:

- Public cohort: `3f1afee47187dedced0c874b25800f62a6ee4463682b656b17c4af1738cb2e85`
- Implementation freeze: `87f2d6fd23f997d6eef411776ca3ec864c8b2495a8c2150be39a282dd90acc1d`
- Training choices: `1dc50b8818e11b04627f945c8993efa9da8206276967274b8ad0eccbd732c731`
- Held-out payoff rows: `58e6fcca910ce725bb02f033cce253a11c5928b28ceb18e03ddc419d028c35a2`
- Analysis: `97df206ee27bb5d151c1608850ab5e5e20fdc0526d7f5088c19a44dd66efcf0f`

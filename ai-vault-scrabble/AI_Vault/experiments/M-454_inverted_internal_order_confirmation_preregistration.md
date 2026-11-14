# M454: Held-out test of inverted internal score tie-break

## Candidate and hypothesis

M453's fresh development study found that history-primary ordering with an actor-unfavorable immediate-score tie-break preserved exact utility and reduced nodes on six of seven groups (geometric mean ratio .754), while actor-favorable priors increased nodes. Freeze only internal mode 3 (`history primary; actor-unfavorable score breaks history ties`) as the treatment. This is a surprising, training-derived candidate; M454 provides its first independent position test.

## Cohort and gates

- Reserve 15 fresh mobility-selfplay validation games on seeds `20267610-20267624`, in three fixed five-game batches.
- Persist public states and candidate-slate widths only. Public audit must pass all trace hashes, seed coverage, tile invariants, and privacy checks, and find at least eight game groups with bag empty, combined rack size <=6, and slate>=16. If it does not, classify source feasibility as insufficient and open no solver outputs.
- On every qualifying row, run fresh exact baseline mode `(root_order=0, internal_order=0)` and treatment `(root_order=0, internal_order=3)`. Alternate arm order by row index. The treatment uses history score as the primary action key; ties favor the actor-unfavorable immediate score. No other setting changes.
- Require every returned action legal, exact utility identical within each pair, and baseline node counts identical to an independent exact baseline rerun on the same positions before comparing treatment. Any mismatch invalidates the experiment.
- Primary: geometric mean of per-position treatment/baseline node ratios <=.85 **and** lower game-macro mean log node ratio in at least 10/15 eligible groups. All solves must complete within a 900-second analysis cap.
- No threshold tuning, repeat analysis, move-regret/strength inference, or production default change. The candidate succeeds only as a search-cost stepping stone; later competitive strength testing at equal compute remains mandatory.

## Falsification

Fail on correctness/integrity/cap breach, geometric ratio >.85, or fewer than ten improving groups. A failure rejects this simple inversion as a general speedup. A pass warrants a separate fixed-clock game-strength experiment, not promotion.

## Reproduction

Freeze collector, public auditor, supervisor, analyzer, protocol, seed ledger, current Rust/Python source and runtime, native extension, and NWL23 lexicon. Run:

```powershell
cd C:\GitHub\scrabble
mitsake\.venv\Scripts\python.exe mitsake\scripts\m454_generator_supervisor.py --preflight
mitsake\.venv\Scripts\python.exe mitsake\scripts\m454_generator_supervisor.py
mitsake\.venv\Scripts\python.exe mitsake\scripts\m454_public_audit.py
mitsake\.venv\Scripts\python.exe mitsake\scripts\m454_inverted_internal_order_analysis.py --preflight
mitsake\.venv\Scripts\python.exe mitsake\scripts\m454_inverted_internal_order_analysis.py
```

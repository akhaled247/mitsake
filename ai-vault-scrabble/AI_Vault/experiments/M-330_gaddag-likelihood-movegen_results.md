# M-330: GADDAG move generation feasibility result

## Preregistered claim and disposition

The proposed GADDAG would preserve complete legal-play and score parity, then reduce median native likelihood time by at least 20% on the frozen M-315 workload, with no p90 regression and no more than 2 GiB additional resident memory. No timing or strength claim was tested. The candidate failed the representation-feasibility gate before frozen-state evaluation: the current KWG node format has 22-bit child pointers and cannot encode the minimized full NWL23 GADDAG.

## Implementation and correctness evidence

- Added opt-in `Kwg::from_gaddag_words` construction from the authorized NWL23 word list and a PyO3 initializer. Production lexicon loading and defaults remain unchanged.
- Added an exact action/score parity fixture for empty-board, blank/repeated-letter, and hook positions. Initial testing exposed a dropped horizontal single-tile cross-word play. Allowing both orientations to report such plays, with existing action deduplication, fixed the fixture.
- Release native build succeeded. `pytest mitsake/tests/test_m330_gaddag.py -q` passed (1 test).
- The full-list builder, using the filtered 196,601-word `Lexicon` set, deterministically produced the error: `minimized GADDAG requires 4663380 KWG nodes; 22-bit arc capacity is 4194304` (2.05 s). The preregistration's transformed-symbol estimate is corrected to 18,644,029 for this list; the earlier 18,840,630 estimate was inaccurate.

## Interpretation

The automaton minimizer reached a representation ceiling, not the 30-minute build limit. Since the candidate cannot be loaded into the current KWG encoding, M-315 parity, paired likelihood timing, p90, and resident-memory gates are unmeasured. This rejects the current 22-bit encoding for this GADDAG; it does not falsify GADDAG move generation itself. No frozen or promotion seeds were consumed.

## Reproduction

```powershell
$env:VIRTUAL_ENV = (Resolve-Path ai-vault-scrabble/.venv).Path
$env:PYTHONPATH = (Resolve-Path mitsake).Path
$env:SCRABBLE_ENGINE = 'rust'
ai-vault-scrabble/.venv/Scripts/maturin.exe develop --release --manifest-path mitsake/scrabble_native/Cargo.toml
ai-vault-scrabble/.venv/Scripts/pytest.exe mitsake/tests/test_m330_gaddag.py -q
```

Full-list feasibility check: construct `Lexicon` from `mitsake/lexicons/nwl23.txt`, pass `sorted(lexicon.words)` to `scrabble_native.init_gaddag_from_words`, and observe the capacity error above.

## Next experiment

M-331 should isolate a wider-pointer GADDAG automaton (at least 23 child-pointer bits) without altering Macondo KWG serialization or the production generator. First measure construction time and peak RSS under M-330's original bounds. If feasible, rerun every M-330 parity and timing gate unchanged; otherwise archive the format/cost failure and choose another structural direction. Do not allocate strength seeds until this exact mechanism screen passes.

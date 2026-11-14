# M534 Macondo internal timing diagnostic

**Status:** instrumentation completed; fixed-state diagnostic only, no strength inference.

- All 9 calls returned a play with complete metrics; all 10 pre-run frozen inputs matched.
- `BestPlay` consumed nearly all process wall: budget 50 median process/internal 3.131/3.055s; 100: 3.0648/2.9923s; 200: 3.0812/3.0138s. Median wall-minus-BestPlay overhead was 0.075s, 0.072s, and 0.068s. The startup/setup explanation for most of the excess is falsified on this fixture.
- Move context was expired on return in 9/9 calls. `LastInferenceCount()` was zero in 9/9. BestPlay details reported 31-32 simulation iterations. Thus the fixture yielded no inferred posterior racks and cannot establish useful inference behavior; the fixed-state budget probe was not a meaningful rack-posterior test. The code path may have attempted inference, but these measurements do not establish how much work inference itself performed.
- No competitive seeds were used. No threshold, strength claim, opponent ranking, default, champion, or EX-182 change.

**Next diagnostic:** select a preregistered later state with a non-bingo opponent move and longer public history, instrument inference work itself (rangefinder leaf count/time), and require nonzero posterior support as a feasibility gate before any competitive comparison.

Artifacts: preregistration, isolated instrumented helper source/tests, runner, pre-run freeze, raw JSON, integrity audit.

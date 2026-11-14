# M507 mechanism oracle results

**PASS: the shared-information-set selector matches exact finite enumeration on the frozen fixtures.** This is a deterministic mechanism test, not a Scrabble-strength result.

- Exact fixtures: 101/101 action/value matches within 1e-09
- Fixed two-world counterexample: clairvoyant response value 0; one response chosen before the hidden refill yields 50
- Generated fixtures: 100, PRNG seed 5072026; positive clairvoyance penalty in 81/100
- Mean clairvoyance penalty over generated fixtures: 19.051

No engine code, match seed, champion configuration, or promotion criterion changed. Next gate: source-level confirmation of the exact sampled-refill visibility in EX-224's native call path; only then consider an opt-in expected-response implementation.

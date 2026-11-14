# M590 E4+S8 equal-clock screen: invalid startup

**Disposition:** INVALID / NATIVE IMPLEMENTATION FAILURE. No outcomes compared.

The five paired seeds 20270178?20270182 are spent and retired. The control panel completed, but the treatment exited at its first search decision: the Rust native candidate ranker rejected `equity4_score8` with `ValueError`. The failure occurred before a treatment game completed. Per preregistration, the paired screen is invalid because both arms did not pass. Control spreads and outcomes were not examined or compared. No strength result is available.

The M589 implementation gate was also incomplete: its original test inherited the suite?s Python engine fixture and did not exercise Rust. M590 revealed this gap. The Rust branch has since been implemented and rebuilt; see `M-589_native_path_correction.md` and `M-589_correction_freeze.json`. These repairs do not revive M590. Any further equal-clock screen must use a wholly fresh paired seed block and a new preregistration/freeze.

Artifacts: `M-590_control_panel.log/json/jsonl` and `M-590_treatment_panel.log/jsonl`.

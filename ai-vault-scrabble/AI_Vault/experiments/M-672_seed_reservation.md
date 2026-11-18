# M672 seed reservation

Reserved 2026-11-16 after the M672 protocol-repair preregistration and before implementation/freeze/panel execution.

- Screen: **20296153-20296157**, five paired games per arm.
- Conditional confirmation: **20296158-20296177**, 20 paired games per arm. Use only if screen integrity passes and registered futility does not trigger.
- Same seed and seat assignment within each pair; control then treatment, sequential. One attempt per stage; no retries, replacement, pooling, or reuse. Any launch, integrity, timeout, or source-freeze failure retires that stage. If the screen fails, retire the conditional confirmation block unused.
- Next fresh external seed after these blocks: **20296178**.

Both ranges are fresh, disjoint from retired M671 seeds 20296128-20296152, and validated with the shared seed validator. The command correction is the only permitted mechanism-adjacent change and is preregistered; M672 must freeze its implementation/runtime before launch.

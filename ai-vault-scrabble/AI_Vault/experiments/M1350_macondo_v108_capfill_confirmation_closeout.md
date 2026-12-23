# M1350 closeout: cap-fill package vs current Macondo

**Disposition: CLOSED / REGISTERED ADVANCE GATE FAILED. No default or adoption change.**

## Design and integrity

This was the preregistered fresh 32-cluster, 64-game-per-arm, seat-swapped comparison of `equity4_score8_capfill` against its `equity_score_union` control, both versus the frozen local Macondo Zig v1.0.8 `go auto` configuration on NWL23/WESPA. Both arms used the registered four-worker, 2,000 ms actor decision deadline and identical EX-182 search settings. The control and treatment independently passed blind integrity audits: 64/64 games each, 32 clusters each, no integrity errors, and the strict 2,050 ms audit ceiling. Their audit input hashes still match all panel, progress, and turn files. The independent paired analysis reproduced the registered 20,000-resample bootstrap exactly (seed 13500001). Seeds 20303052?20303083 are consumed after both arms, audits, and summary succeeded. Smoke seed 20303084 remains consumed; failed handshake seed 20303051 remains invoked-retired.

## Results

| Arm | W-D-L vs Macondo | Mean per-game spread | Mitsake search decision time | Macondo decision time |
| --- | ---: | ---: | ---: | ---: |
| `equity_score_union` control | 23-0-41 | -14.875 | 686,360.215 ms | 1,230,758.122 ms |
| `equity4_score8_capfill` treatment | 26-0-38 | -5.921875 | 878,375.043 ms | 1,122,304.498 ms |

Treatment-minus-control paired cluster match points were **+0.046875 per cluster** (95% CI [-0.109375, +0.21875]); the preregistered bar was at least +0.05 with lower CI above zero. Paired spread was **+8.953125 points per cluster** (95% CI [-22.046875, +41.1875]); the bar was at least +8 with lower CI above zero. Treatment's absolute mean spread was **-5.921875** (95% CI [-28.0, +17.71875]); it did not meet the +8 and positive-lower-bound requirement. The fixed advance gate therefore failed on every confidence-bound requirement, and also narrowly missed the point MP bar.

The candidate used 192,014.828 ms more Mitsake search time over its 64 games (+28.0%); combined Mitsake plus Macondo decision time was 2,000,679.541 ms vs 1,917,118.337 ms for control (+4.4%). Requested per-decision clocks and worker settings were matched, but realized total search time was not. This descriptive W/D/L/spread signal is uncertain and does not establish strength superiority. The result applies only to this accessible Macondo version/configuration and makes no claim about MAGPIE, Quackle, Elite, or inaccessible versions.

## Evidence

- Preregistration: `M1350_macondo_v108_capfill_confirmation_preregistration.md`; protocol amendment: `M1350_protocol_amendment_01.md`.
- Frozen inputs: `M1350_source_freeze_v02.json`.
- Blind audits: `M1350_main_control_audit.json`, `M1350_main_treatment_audit.json`.
- Panels, progress, and turn telemetry: `M1350_main_{control,treatment}_{panel,progress,turns}.*`.
- Registered summary: `M1350_summary.json`.


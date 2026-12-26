# M1454 closeout: overrun not reproduced on one root

On fresh seed 20303717, the first eligible root had 12 tiles in the bag. Depth1 took 37.854 ms; depth2 took 122.200 ms. Native telemetry reported a 1,800 ms effective cap, no cap hit, 24 full trials, zero fallback trials, 1.799 ms root move generation, and zero deadline overrun. This does not explain M1453's 3,874.171 ms call and is too small a sample to characterize tail behavior. No action or terminal outcome was analyzed.

Evidence: `M1454_depth2_clock_attribution.json` and `M1454_source_freeze.json`. Next: M1455 profiles 12 fresh roots without continuing games or inspecting move quality.

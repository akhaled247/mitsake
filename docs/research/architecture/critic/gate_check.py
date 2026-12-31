"""Read-only Critic gate checklist for post-halt Phase 1/repro and O1.

Checks committed Development artifacts against Critic REVISE items (see
CRITIC_POST_HALT_REVIEW_2026-12-31.md) and recomputes headline numbers.
No writes, no panels, no M2b/M3/Phase 2 execution.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
ARCH = ROOT / "docs" / "research" / "architecture"
REVIEW = ARCH / "CRITIC_POST_HALT_REVIEW_2026-12-31.md"


def check(label, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + label + ((": " + detail) if detail else ""))
    return bool(ok)


def main():
    results = []
    man = (ARCH / "NEURAL_RESET_PHASE1_NEGATIVE_RESULTS_2026-12-31.md").read_text(encoding="utf-8")
    opt = (ARCH / "NEURAL_RESET_PHASE2_OPTIONS_2026-12-31.md").read_text(encoding="utf-8")
    pre = (ARCH / "NEURAL_RESET_O1_ALLOCATION_PREREG_2026-12-31.md").read_text(encoding="utf-8")
    rep = (ARCH / "reproducibility" / "README.md").read_text(encoding="utf-8")
    panels_src = (ARCH / "tools" / "m1_panels.py").read_text(encoding="utf-8")
    combined = man + "\n" + rep

    # 1. README hashes
    pairs = re.findall(r"([0-9a-f]{64})\s+(\S+)", rep)
    bad = []
    for h, name in pairs:
        p = ARCH / name
        if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest() != h:
            bad.append(name)
    results.append(check("README artifact hashes", len(pairs) >= 15 and not bad, f"{len(pairs)-len(bad)}/{len(pairs)}"))

    # 2. manuscript unit error
    results.append(check("abstract 0.09 MP / percentage-point unit fixed",
                         "win-rate points" not in man and ("percentage points" in man or "match-point" in man),
                         "no 'win-rate points'; state ~9 percentage points"))

    # 3. M2 scale/baseline caveat
    scale_ok = ("ranking score" in man or "scale" in man) and ("post-hoc" in man or "addendum" in man)
    results.append(check("M2 ranking-scale baseline caveat + post-hoc ridge disclosure", scale_ok))

    # 4. KLV2-derived feature disclosure (must be in manuscript and package README)
    klv2_man = bool(re.search(r"KLV2[- ]derived|derived[^.\n]*KLV2", man, re.I | re.S))
    klv2_rep = bool(re.search(r"KLV2[- ]derived|derived[^.\n]*KLV2", rep, re.I | re.S))
    results.append(check("KLV2-derived feature local-only disclosure (manuscript+README)", klv2_man and klv2_rep))

    # 4b. hardware claim accuracy (whitepaper 7.3: host is mid-tier, not low-end)
    hw_ok = ("low-end CPU" not in man) and ("Ryzen 7 PRO 8840HS" in combined or "mid-tier" in combined)
    results.append(check("hardware wording: mid-tier host, no untested low-end CPU claim", hw_ok))

    # 5. Repo-reproducible 18-panel post-mortem
    pm = json.loads((ARCH / "M1_PANEL_POSTMORTEM.json").read_text())
    dev = [p for p in pm["panels"] if p["kind"] != "gated_tier2_160"]
    dev_repo = [p.get("repo_copy") for p in dev]
    temp_dep = "C:\\Users" in panels_src or "AppData" in panels_src
    results.append(check("18-panel post-mortem repo-reproducible (no temp reliance)",
                         (not temp_dep) and all(dev_repo), f"dev repo_copy={sum(1 for x in dev_repo if x)}/{len(dev_repo)} temp_dep={temp_dep}"))
    # 5b. clean-repo regeneration of the committed post-mortem JSON
    import importlib.util
    import os
    os.environ.pop("M1_PANEL_TEMP_ROOT", None)
    spec = importlib.util.spec_from_file_location("m1_panels_critic", ARCH / "tools" / "m1_panels.py")
    mp = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mp)
    clean_panels = [mp.record(d, "gated_tier2_160") for d in mp.GATED]
    clean_panels += [mp.record(d, "dev_ge40") for d in mp.DEV]
    clean_ok = (clean_panels == pm["panels"]) and (pm.get("aborted", {}).get("chunk_jsons_present") is None)
    results.append(check("clean-repo regeneration equals committed M1_PANEL_POSTMORTEM panels/aborted",
                         clean_ok, "run without M1_PANEL_TEMP_ROOT must reproduce artifact content"))

    # 6. Options prior evidence
    prior_tokens = ["M-749", "M-758", "M-759", "M-1481", "RECONSIDERATION"]
    missing = [t for t in prior_tokens if t not in (opt + "\n" + pre)]
    results.append(check("options/prereg cite prior allocation evidence", not missing, f"missing={missing}"))

    # 7. deeper classical search option (must be a listed option block, not just a mention)
    opt_blocks = re.split(r"\n### ", opt)[1:]
    deeper_ok = any(
        ("deeper" in b.lower() or "depth-2" in b.lower()) and ("confirm" in b.lower() or "panel" in b.lower())
        and ("classical" in b.lower() or "search" in b.lower())
        for b in opt_blocks
        if not b.lower().startswith("explicitly not proposed")
    )
    results.append(check("options include/rank direct deeper-classical confirmation", deeper_ok))

    # 8. screen power (must address screen false-promotion, not just panel power)
    power_ok = bool(re.search(r"false[- ]promotion|null pass|winner.s curse|screen power|power calculation", opt + "\n" + pre, re.I))
    results.append(check("O1 screen power / false-promotion plan", power_ok))

    # 9. seed collision: active root seed block must not reuse m0_probes range
    roots_m = re.search(r"Roots:[^\n]*?(\d{10})", pre)
    root_seed = roots_m.group(1) if roots_m else ""
    results.append(check("O1 roots avoid m0_probes seed range 1876000001+",
                         bool(root_seed) and not root_seed.startswith("187600"),
                         f"active_root_seed={root_seed or 'UNPARSED'}"))

    # 10. O2/O3 prior negative evidence matrix
    o2_ok = ("posterior" in opt.lower() and ("prior" in opt.lower() or "negative" in opt.lower()))
    o3_ok = ("endgame" in opt.lower() and ("prior" in opt.lower() or "negative" in opt.lower() or "closed" in opt.lower()))
    results.append(check("O2/O3 prior-negative evidence acknowledged", o2_ok and o3_ok))

    # 11. headline numeric rechecks
    pm_ok = len(pm["panels"]) == 18 and sum(p["kind"] == "gated_tier2_160" for p in pm["panels"]) == 11
    for p in pm["panels"]:
        n = p["pairs"]
        for sd, mde in (("delta_mp_sd", "mde_mp_observed"), ("delta_spread_sd_from_rows", "mde_spread_observed")):
            if p.get(sd) and n:
                pm_ok = pm_ok and abs(2.80 * p[sd] / math.sqrt(n) - p[mde]) < 1e-9
    results.append(check("M1 18-panel counts + MDE formula", pm_ok))

    d3 = json.loads((ARCH / "M2B_D3.json").read_text())
    agree = sum(1 for r in d3["rows"] if r["agree"]) / len(d3["rows"])
    results.append(check("M2b D3 split-half agreement 0.22 + GO=false",
                         abs(agree - 0.22) < 1e-9 and not d3["GO_to_step1_consideration"]))

    m2 = json.loads((ARCH / "M2_RESULTS.json").read_text())
    gates = m2["gates"]
    results.append(check("M2 gate failed on NDCG/top1/batch1 latency (WH passes)",
                         (not gates["ndcg_rel_ge_0p5pct"]) and (not gates["top1_rel_ge_0p5pct"])
                         and (not gates["latency_batch1_le_10us"])
                         and gates["brier_rel_ge_1pct"] and gates["calibration_slope_in_0p9_1p1"]))

    print("\nRESULT:", "ALL PASS" if all(results) else "REVISE (failed items above)")
    return 0 if all(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())

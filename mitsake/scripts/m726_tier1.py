"""Pre-reservation Tier1 gate for the M726 equal-call support comparison."""
from __future__ import annotations
import hashlib, json, subprocess, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
EXP=ROOT/"ai-vault-scrabble"/"AI_Vault"/"experiments"
OUT=EXP/"M-726_tier1_validation.json"
PREREG=EXP/"M-726_fill12_root_support_preregistration.md"
AMEND=EXP/"M-726_preregistration_amendment_runtime_retry.md"
SLATE=EXP/"M-725_post_disposition_three_family_slate.md"
PROBE=EXP/"M-726_retry1_runtime_probe.json"
RESERVE=EXP/"M-726_seed_reservation.json"
COHORT=EXP/"M-726_target_cohort.json"

def sha(b:bytes)->str:return hashlib.sha256(b).hexdigest()
def canonical(v:dict)->str:return sha(json.dumps(v,sort_keys=True,separators=(",",":")).encode())

def main():
    if OUT.exists(): raise FileExistsError("refusing to overwrite M726 Tier1 artifact")
    if RESERVE.exists() or COHORT.exists(): raise RuntimeError("Tier1 must precede target reservation")
    probe=json.loads(PROBE.read_text(encoding="utf-8")); body=dict(probe); psha=body.pop("probe_sha256",None)
    checks=probe.get("support_checks",{})
    if (probe.get("status")!="PASS" or psha!=canonical(body) or probe.get("calls")!=640
        or probe.get("root_seconds",9999)>180 or probe.get("fixture_scan_seconds",99999)>600
        or probe.get("peak_worker_rss_bytes",999999999)>512*1024*1024
        or probe.get("numeric_values_persisted") is not False or not probe.get("board_immutable")
        or not checks.get("passed") or not checks.get("python_rust_legal_sets_equal")
        or not checks.get("control_is_legal") or not checks.get("treatment_is_legal")
        or not checks.get("treatment_count_expected")):
        raise RuntimeError("M726 seed-free runtime/parity contract failed")
    test=ROOT/"mitsake"/"tests"/"test_m726_fill12_support.py"
    run=subprocess.run([sys.executable,"-m","pytest","--override-ini","addopts=",str(test),"-q"],
        cwd=ROOT/"mitsake",capture_output=True,text=True)
    output=(run.stdout+run.stderr).strip()
    if run.returncode or "8 passed" not in output: raise RuntimeError(f"M726 focused Tier1 failed: {output}")
    report={"experiment":"M726","status":"PASS_PRE_RESERVATION","tier":1,
        "preregistration_sha256":sha(PREREG.read_bytes()),"amendment_sha256":sha(AMEND.read_bytes()),
        "three_family_slate_sha256":sha(SLATE.read_bytes()),"runtime_probe_sha256":psha,
        "fixture_seed":probe["fixture_seed"],"runtime_calls":probe["calls"],
        "runtime_seconds":probe["root_seconds"],"support_checks":checks,
        "focused_test":{"path":str(test.relative_to(ROOT)),"passed":"8 passed","output":output},
        "target_seed_reservation_exists":False,"target_cohort_exists":False,
        "numeric_values_used_for_selection_or_tuning":False}
    report["tier1_sha256"]=canonical(report)
    OUT.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"status":report["status"],"tier1_sha256":report["tier1_sha256"],
        "runtime_seconds":report["runtime_seconds"],"focused_test":report["focused_test"]["passed"]},indent=2))
if __name__=="__main__":main()

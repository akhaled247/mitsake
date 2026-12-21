"""M-973 research-only freeze and one-shot outcome-blind launcher.

Never read or print result content here. GPL-linked sources remain in .tools.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from datetime import datetime, timezone

ROOT = Path(r"C:\GitHub\scrabble")
WORKTREE = Path(r"C:\GitHub\scrabble-wt-m972-fast-ml")
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
BUILD = ROOT / ".tools/macondo-m972-14c080b"
DATA = ROOT / ".tools/macondo-v0.13.8/data"
BRIDGE = ROOT / ".tools/m972-bridge"
SITE = WORKTREE / "mitsake/isolated_native_site"
PY = ROOT / "mitsake/.venv/Scripts/python.exe"
FREEZE = EXP / "M-973_candidate_freeze_manifest.json"
REGISTRY = ROOT / "docs/plan/benchmark-seeds.md"
PINNED_COMMIT = "14c080b576080ab38d090bfd238a83092f7f59d3"
EXPECTED = {
    "nwl23_kwg": "3e74af981fdd974e107283f686da0fe4b7ec84ad0d825d444330c338c33b91ba",
    "nwl23_klv2": "37dea945c29c3773eb4cd5a4117f3d3256c8b548cd3bf3b5ce8a219cb5e0a3fa",
    "fast_ml_onnx": "3a10cd7a0e12707c2bdf734035cc7dbb9077f481ef0c6ea30e7685f53d697f52",
    "opponent_exe": "530a44ba0c824b21ba93a6e4d598492c81b8c8aa869c3f18db5a130fa0e43b46",
    "bridge_exe": "bf19b0bdea96ff22831c38c5bce4b4ffe812c791fed9675adca096a2ca5be591",
    "native_loaded_pyd": "b39eb40b90697553d79b4bf73d754ca30067b291ba1ed208bc7a4c2bf540a328",
    "candidate_search_source": "00fc4c7836c9215a23b56e7ddce09832d5416c708c1d5c3067a02e1f65d76ae6",
}
FILES = {
    "opponent_exe": BUILD / "macondo.exe",
    "opponent_source": BUILD / "ai/bot/bot_player.go",
    "opponent_config_source": BUILD / "config/config.go",
    "opponent_lexicon_source": BUILD / "lexicon/download.go",
    "bridge_exe": BRIDGE / "macondo-cgp-bot.exe",
    "bridge_source": BRIDGE / "main.go",
    "bridge_module": BRIDGE / "go.mod",
    "bridge_path_test": BRIDGE / "m973_data_path_test.go",
    "nwl23_kwg": DATA / "lexica/gaddag/NWL23.kwg",
    "nwl23_klv2": DATA / "lexica/gaddag/NWL23.klv2",
    "fast_ml_onnx": DATA / "strategy/default/models/macondo-nn/1/model.onnx",
    "mitsake_nwl23_text": WORKTREE / "mitsake/lexicons/nwl23.txt",
    "native_wheel": WORKTREE / "mitsake/scrabble_native/target-m972iso/wheels/scrabble_native-0.1.0-cp313-cp313-win_amd64.whl",
    "native_loaded_pyd": SITE / "scrabble_native/scrabble_native.cp313-win_amd64.pyd",
    "candidate_search_source": WORKTREE / "mitsake/scrabble_native/src/search.rs",
    "candidate_python_client": WORKTREE / "mitsake/scrabble_engine/macondo_client.py",
    "candidate_path_test": WORKTREE / "mitsake/tests/test_m973_data_path.py",
    "base_panel": ROOT / "mitsake/scripts/m962_outcome_blind_panel.py",
    "external_panel": WORKTREE / "mitsake/scripts/ex043_macondo_panel.py",
    "m972_wrapper": EXP / "M-972_outcome_blind_panel.py",
    "launcher": Path(__file__),
}


def sha(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def output(command, cwd=ROOT):
    return subprocess.check_output(command, cwd=cwd, text=True).rstrip("\r\n")


def identity():
    head = output(["git", "rev-parse", "HEAD"], WORKTREE)
    assert head == "cf6cd80f7ba9545256b1a399a4bfde6c51121958"
    assert output(["git", "rev-parse", "HEAD"], BUILD) == PINNED_COMMIT
    assert not output(["git", "status", "--porcelain", "--untracked-files=no"], BUILD)
    status = output(["git", "status", "--porcelain", "--untracked-files=no"], WORKTREE).splitlines()
    assert sorted(status) == sorted([
        " M mitsake/scrabble_engine/macondo_client.py",
        " M mitsake/scrabble_native/src/search.rs",
    ]), status
    info = output(["go", "version", "-m", str(FILES["opponent_exe"])])
    assert f"vcs.revision={PINNED_COMMIT}" in info and "vcs.modified=false" in info
    return head, hashlib.sha256(subprocess.check_output(
        ["git", "diff", "--binary", "--", "mitsake/scrabble_engine/macondo_client.py",
         "mitsake/scrabble_native/src/search.rs"], cwd=WORKTREE,
    )).hexdigest(), info


def snapshot():
    head, diff, info = identity()
    pins = {name: {"path": str(path.resolve()), "sha256": sha(path)}
            for name, path in FILES.items()}
    for name, expected in EXPECTED.items():
        assert pins[name]["sha256"] == expected, name
    return {
        "experiment_id": "M-973", "status": "pre_smoke_frozen",
        "opponent_commit": PINNED_COMMIT, "opponent_build_info": info,
        "candidate_head": head, "candidate_diff_sha256": diff,
        "data_root": str(DATA.resolve()), "macondo_build": str(BUILD.resolve()),
        "official_seeds": "20300275-20300374 RESERVED_NOT_INVOKED",
        "files": pins,
    }


def verify():
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    assert frozen == snapshot(), "M-973 frozen inputs differ"
    return frozen


def launch(panel):
    raise RuntimeError(
        "M-973 pre-smoke integrity stop: isolated merge drops required telemetry; "
        "this path-only route must not launch a game"
    )
    frozen = verify()
    registry = REGISTRY.read_text(encoding="utf-8")
    row = next((line for line in registry.splitlines()
                if line.startswith("| 20300275 | 100 | 20300374 |")), None)
    required = "INVOKED_RETIRED" if panel else "RESERVED_NOT_INVOKED"
    assert row and f"| {required} |" in row
    if panel:
        audit = json.loads((EXP / "M-973_smoke_integrity.json").read_text(encoding="utf-8"))
        assert audit["overall"] == "pass" and audit["official_panel_launched"] is False
        assert frozen["official_seeds"].endswith("RESERVED_NOT_INVOKED")
    prefix = "M-973" if panel else "M-973_smoke_97300001"
    out = EXP / (prefix + "_panel_stdout.log")
    err = EXP / (prefix + "_panel_stderr.log")
    result = EXP / (prefix + "_results.json")
    trace = EXP / (prefix + "_helper_trace.jsonl")
    status = EXP / (prefix + "_process_status.json")
    assert not any(path.exists() for path in (out, err, result, trace, status)), "outputs exist"
    env = dict(os.environ)
    env.update({
        "PYTHONPATH": os.pathsep.join((str(WORKTREE / "mitsake"), str(SITE))),
        "PYO3_PYTHON": str(PY),
        "SCRABBLE_ENGINE": "rust",
        "MITSAKE_SEARCH_PARALLEL_WORKERS": "1",
        "MACONDO_BOT_SIM_THREADS": "1",
        "GOMAXPROCS": "1",
        "MACONDO_BOT_DECISION_TIMEOUT_SEC": "10.0",
        "MACONDO_CGP_BOT_TIMEOUT": "20",
        "MACONDO_DEFAULT_LEXICON": "NWL23",
        "MACONDO_DIR": str(BUILD),
        "MACONDO_DATA_PATH": str(DATA),
        "MACONDO_CGP_BOT_EXE": str(FILES["bridge_exe"]),
        "MITSAKE_NWL23_KLV2_PATH": str(FILES["nwl23_klv2"]),
        "MITSAKE_MACONDO_HELPER_TRACE_JSONL": str(trace),
        "MITSAKE_ISOLATED_NATIVE_SITE": str(SITE),
        "EX043_OPPONENT_VERSION": "v0.13.8-lineage+" + PINNED_COMMIT + "+NWL23+FAST_ML_BOT",
    })
    for key in ("MACONDO_BOT_MASTER_SEED", "MACONDO_BOT_SEED",
                "MITSAKE_PANEL_ALLOW_LIVE_HEAD", "MITSAKE_MACONDO_HELPER_CPU_LIMIT_SEC"):
        env.pop(key, None)
    args = [
        str(PY), str(FILES["m972_wrapper"]),
        "--isolated-worktree", str(WORKTREE), "--experiment-id", "M-973",
        "--base-seed", "20300275" if panel else "97300001",
        "--games", "200" if panel else "1",
        "--macondo-opponent", "macondo-fast-ml", "--macondo-dir", str(BUILD),
        "--lexicon", r"lexicons\nwl23.txt", "--search-rollout-depth", "2",
        "--search-rollout-depth-ms-cap", "10000", "--search-candidates", "6",
        "--search-trials", "4", "--search-candidate-pool", "equity",
        "--search-total-decision-deadline-ms", "10000",
        "--search-warmup-native", "--json-out", str(result),
    ]
    if panel:
        args.append("--seat-swap-pairs")
    start = datetime.now(timezone.utc).isoformat()
    started = time.monotonic()
    rc = None
    timed_out = False
    try:
        with out.open("xb") as stdout, err.open("xb") as stderr:
            proc = subprocess.Popen(args, cwd=WORKTREE, env=env, stdout=stdout, stderr=stderr)
            try:
                rc = proc.wait(timeout=57600 if panel else 3600)
            except subprocess.TimeoutExpired:
                timed_out = True
                proc.kill()
                rc = proc.wait()
    finally:
        status.write_text(json.dumps({
            "experiment_id": "M-973", "mode": "official" if panel else "nonofficial_smoke",
            "exit_code": rc, "timed_out": timed_out,
            "utc_start": start, "utc_end": datetime.now(timezone.utc).isoformat(),
            "monotonic_wall_seconds": time.monotonic() - started,
            "results_exists": result.exists(), "trace_exists": trace.exists(),
        }), encoding="utf-8")
    return rc or (1 if timed_out else 0)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("mode", choices=("freeze", "verify", "smoke", "panel"))
    mode = cli.parse_args().mode
    if mode == "freeze":
        assert not FREEZE.exists(), "freeze already exists"
        FREEZE.write_text(json.dumps(snapshot(), indent=2) + "\n", encoding="utf-8")
    elif mode == "verify":
        verify()
        print("M-973 freeze verified; no game started")
    else:
        sys.exit(launch(mode == "panel"))

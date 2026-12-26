"""Outcome-blind M1445 activation screen for MAGPIE v0.2.0 RLAMC."""
from __future__ import annotations

import hashlib
import json
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.lexicon import Lexicon
from scrabble_engine.m692_public_data import deserialize_view
from scrabble_engine.tiles import rack_token
from scripts import m1083_magpie_feasibility as magpie

SOURCE = REPO / "ai-vault-scrabble/AI_Vault/experiments/M1089_magpie_progress.jsonl"
OUTPUT = REPO / "ai-vault-scrabble/AI_Vault/experiments/M1445_results.json"
TARGET_ROOTS = 12
MAX_WALL_MS = 2_000.0
T_LIM = 1.2
PLIES = 7
WORKERS = 4
SEED_BASE = 14450000


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def roots_from_closed_public_cohort(lexicon: Lexicon) -> list[tuple[int, int, object, str]]:
    by_seed: dict[int, tuple[int, int, object, str]] = {}
    with SOURCE.open("r", encoding="utf-8") as stream:
        for line in stream:
            if not re.search(r'"event_type"\s*:\s*"decision_start"', line):
                continue
            row = json.loads(line)
            if row.get("event_type") != "decision_start" or row.get("actor") != "MAGPIE":
                continue
            public = row.get("public_view_before")
            if not isinstance(public, dict) or int(public.get("bag_count", -1)) not in range(4, 8):
                continue
            seed = int(row["source_seed"])
            if seed in by_seed:
                continue
            view = deserialize_view(public, lexicon)
            root_hash = hashlib.sha256(
                json.dumps(public, sort_keys=True, separators=(",", ":")).encode()
            ).hexdigest()
            by_seed[seed] = (seed, int(row["turn_index"]), view, root_hash)
    selected = sorted(
        by_seed.values(),
        key=lambda item: hashlib.sha256(str(item[0]).encode()).hexdigest(),
    )[:TARGET_ROOTS]
    return selected


def run_policy(session: magpie.MagpieProcess, view, *, command: str, seed: int) -> dict:
    cgp, rack_policy = magpie.build_public_cgp(view)
    session._write("cgp " + cgp)
    session._write(f"rg {rack_token(view.rack)} -seed {seed}")
    full = (
        f"{command} - -plies {PLIES} -tlim {T_LIM:.3f} -threads {WORKERS} "
        f"-sinfer false -seed {seed}\nversion"
    )
    started = time.perf_counter()
    output = session._command(full, marker="0.2.0", timeout=T_LIM + 5.0)
    wall_ms = (time.perf_counter() - started) * 1000.0
    _, action = magpie.parse_rank_one(output, view)
    iters = re.findall(r"\bIters:\s*(\d+)", output)
    reported_time = re.findall(r"\bTime:\s*([0-9.]+)\s*seconds", output)
    status = re.findall(r"\bStatus:\s*(.+)", output)
    return {
        "legal": True,
        "action_hash": hashlib.sha256(action.encode()).hexdigest(),
        "iterations": int(iters[-1]) if iters else None,
        "reported_seconds": float(reported_time[-1]) if reported_time else None,
        "status": status[-1].strip() if status else None,
        "wall_ms": round(wall_ms, 3),
        "rack_policy": rack_policy,
    }


def main() -> int:
    lex_path = ROOT / "lexicons/nwl23.txt"
    lexicon = Lexicon(lex_path.read_text(encoding="utf-8").splitlines(),
                      name="NWL23", path=str(lex_path))
    roots = roots_from_closed_public_cohort(lexicon)
    if len(roots) != TARGET_ROOTS:
        result = {
            "experiment": "M1445 MAGPIE RLAMC activation screen",
            "decision": "INFEASIBLE",
            "eligible_distinct_source_seeds": len(roots),
            "required_roots": TARGET_ROOTS,
            "source_sha256": sha256(SOURCE),
        }
        OUTPUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(json.dumps(result, sort_keys=True))
        return 0

    table = magpie.MAGPIE_DATA / "strategy/winpct_english.csv"
    meta = {
        "experiment": "M1445 MAGPIE RLAMC activation screen",
        "roots": [],
        "source_roots": TARGET_ROOTS,
        "decision": None,
        "hashes": {
            "runner": sha256(Path(__file__).resolve()),
            "adapter": sha256(Path(magpie.__file__).resolve()),
            "binary": sha256(magpie.MAGPIE_EXE),
            "table": sha256(table),
            "lexicon": sha256(lex_path),
            "source": sha256(SOURCE),
        },
        "profiles": {
            "control": "simulate",
            "candidate": "rsimulate (default RLAMC)",
            "plies": PLIES,
            "tlim_seconds": T_LIM,
            "workers": WORKERS,
            "wall_limit_ms": MAX_WALL_MS,
            "same_seed_within_root": True,
        },
    }
    session = magpie.MagpieProcess(SEED_BASE, startup_timeout=600.0, startup_attempts=1)
    try:
        for index, (source_seed, turn_index, view, root_hash) in enumerate(roots):
            root_seed = SEED_BASE + index
            control = run_policy(session, view, command="simulate", seed=root_seed)
            candidate = run_policy(session, view, command="rsimulate", seed=root_seed)
            meta["roots"].append({
                "cluster_hash": hashlib.sha256(str(source_seed).encode()).hexdigest(),
                "turn_index": turn_index,
                "bag_count": view.bag_count,
                "root_public_hash": root_hash,
                "control": control,
                "candidate": candidate,
                "changed": control["action_hash"] != candidate["action_hash"],
            })
    finally:
        session.close()

    complete_legal = all(
        row[arm]["legal"] and row[arm]["iterations"] is not None
        for row in meta["roots"] for arm in ("control", "candidate")
    )
    max_wall = max(
        row[arm]["wall_ms"] for row in meta["roots"] for arm in ("control", "candidate")
    )
    changed = sum(bool(row["changed"]) for row in meta["roots"])
    meta["summary"] = {
        "completed_root_pairs": len(meta["roots"]),
        "changed_choices": changed,
        "max_call_wall_ms": round(max_wall, 3),
        "all_legal_and_positive_iterations": complete_legal,
    }
    meta["decision"] = (
        "ACTIVATION_PASS"
        if complete_legal and max_wall <= MAX_WALL_MS and changed >= 1
        else "CLOSE_PROFILE"
    )
    OUTPUT.write_text(json.dumps(meta, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(meta["summary"] | {"decision": meta["decision"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

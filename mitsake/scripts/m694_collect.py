"""M694 fresh, bounded quota collection of public NWL23 decision roots."""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
FREEZE = EXP / "M-694_implementation_freeze_retry1.json"
sys.path.insert(0, str(ENGINE))
sys.path.insert(0, str(ENGINE / "scripts"))

DEV_FRAME = (6940201, 6940450)
HOLDOUT_FRAME = (6941001, 6941250)
QUOTA = 10


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_m694_freeze() -> dict:
    data = json.loads(FREEZE.read_text(encoding="utf-8"))
    body = dict(data)
    recorded = body.pop("freeze_sha256", None)
    actual = hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    if data.get("status") != "FROZEN_PRE_COLLECTION" or actual != recorded:
        raise RuntimeError("M694 source freeze missing or invalid")
    for item in data["frozen_files"]:
        path = ROOT / item["path"]
        if not path.is_file() or path.stat().st_size != item["bytes"] or digest(path) != item["sha256"]:
            raise RuntimeError(f"M694 frozen source mismatch: {item['path']}")
    native = Path(data["native_extension"])
    if digest(native) != data["native_sha256"]:
        raise RuntimeError("M694 native binary changed")
    for label, path_key, sha_key in (
        ("lexicon", "lexicon_path", "lexicon_sha256"),
        ("leave table", "leave_table_path", "leave_table_sha256"),
    ):
        if digest(Path(data[path_key])) != data[sha_key]:
            raise RuntimeError(f"M694 {label} changed")
    preflight = json.loads((EXP / "M-694_runtime_preflight_retry1.json").read_text(encoding="utf-8"))
    if preflight.get("status") != "PASS" or preflight.get("implementation_freeze_sha256") != digest(FREEZE):
        raise RuntimeError("M694 source seeds require the passing retry-1 fixture preflight")
    return data


def verify_dev_quota() -> None:
    path = EXP / "M-694_development_cohort.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    body = dict(payload)
    recorded = body.pop("cohort_sha256", None)
    actual = hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    if (payload.get("status") != "QUOTA_COMPLETE" or recorded != actual
            or len(payload.get("roots", [])) != QUOTA):
        raise RuntimeError("M694 heldout collection requires frozen ten-root development cohort")
    freeze = json.loads((EXP / "M-694_development_cohort_freeze.json").read_text(encoding="utf-8"))
    if freeze.get("cohort_sha256") != digest(path):
        raise RuntimeError("M694 development cohort freeze mismatch")


def collect(stage: str) -> None:
    frozen = verify_m694_freeze()
    if stage not in {"development", "heldout"}:
        raise SystemExit("stage must be development or heldout")
    if stage == "heldout":
        verify_dev_quota()
    out = EXP / f"M-694_{stage}_cohort.json"
    if out.exists():
        raise FileExistsError(f"refusing to repeat M694 {stage} source collection")

    from m684_generation_feasibility import GeneratorAgent, verify_freeze as verify_m684
    from scrabble_engine.agents import RandomAgent
    from scrabble_engine.game import Game, play_match
    from scrabble_engine.lexicon import get_cached_lexicon

    m684 = verify_m684()
    if digest(EXP / "M-684_implementation_freeze.json") != frozen["m684_generator_freeze_sha256"]:
        raise RuntimeError("M684 generator freeze differs from M694 source freeze")
    lexicon = get_cached_lexicon(frozen["lexicon_path"])
    low, high = DEV_FRAME if stage == "development" else HOLDOUT_FRAME
    roots, games = [], []
    started = time.monotonic()
    for offset, seed in enumerate(range(low, high + 1), 1):
        game = Game.new(lexicon, seed=seed)
        captured, rows = [False], []
        agents = [GeneratorAgent(
            game, RandomAgent(seed=seed * 2 + player), seed,
            "state_directed", captured, rows,
        ) for player in (0, 1)]
        play_match(game, lambda player: agents[player], max_turns=120)
        game.assert_tile_invariant()
        if not game.over:
            raise RuntimeError(f"M694 incomplete source game at seed {seed}; retire full block")
        games.append({"seed": seed, "terminal": True,
                      "end_reason": game.end_reason, "plies": len(game.history),
                      "eligible": bool(captured[0])})
        if captured[0]:
            if len(rows) != 1:
                raise AssertionError("M694 source game yielded multiple roots")
            row = rows[0]
            public_sha = hashlib.sha256(json.dumps(
                row, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
            roots.append({"source_seed": seed, "turn_index": row["turn_index"],
                          "public_root_sha256": public_sha, "public_state": row})
        if len(roots) == QUOTA:
            break
        if offset % 25 == 0:
            print(f"M694 {stage}: games={offset}; roots={len(roots)}/{QUOTA}; "
                  f"elapsed={time.monotonic()-started:.1f}s", flush=True)

    status = "QUOTA_COMPLETE" if len(roots) == QUOTA else "QUOTA_FAILURE"
    body = {
        "experiment": "M694", "stage": stage, "status": status,
        "seed_frame": [low, high], "quota": QUOTA,
        "games_attempted": len(games), "roots_count": len(roots),
        "generator": "frozen M684 GeneratorAgent(state_directed), fresh source seeds",
        "eligibility": "first public seven-tile state, bag 1-3, opponent rack positive, 4-40 legal plays",
        "implementation_freeze_sha256": digest(FREEZE),
        "m684_generator_freeze_sha256": digest(EXP / "M-684_implementation_freeze.json"),
        "lexicon_sha256": frozen["lexicon_sha256"],
        "hidden_rack_or_bag_order_serialized": False,
        "algorithm_values_computed": False,
        "elapsed_seconds": round(time.monotonic() - started, 6),
        "games": games, "roots": roots,
    }
    body["cohort_sha256"] = hashlib.sha256(
        json.dumps(body, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    out.write_text(json.dumps(body, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: body[k] for k in (
        "experiment", "stage", "status", "games_attempted", "roots_count",
        "elapsed_seconds", "cohort_sha256",
    )}, indent=2))
    if status != "QUOTA_COMPLETE":
        raise SystemExit(f"M694 {stage} quota infeasible; retire complete reserved frame")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: m694_collect.py development|heldout")
    collect(sys.argv[1])

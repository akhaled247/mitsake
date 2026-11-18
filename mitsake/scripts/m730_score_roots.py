"""One-shot common-world native depth-2 labels for M730 public roots."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np

ENGINE = Path(__file__).resolve().parents[1]
REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ENGINE))
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
ROOT_FILES = {name: EXP / f"M-730_{name}_roots.json" for name in ("fixture", "development", "heldout")}
OUT_FILES = {name: EXP / f"M-730_{name}_labels.jsonl" for name in ROOT_FILES}
CALLS_PER_ROOT = 12 * 128
MAX_ROOT_SECONDS = 120.0


def digest_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def world_rng(split: str, row: dict) -> np.random.Generator:
    material = f"M730|{split}|{row['source_seed']}|{row['turn_index']}".encode()
    seed = int.from_bytes(hashlib.sha256(material).digest()[:8], "little")
    return np.random.Generator(np.random.PCG64(seed))


def trial_seed(split: str, row: dict) -> int:
    material = f"M730-value|{split}|{row['source_seed']}|{row['turn_index']}".encode()
    return int.from_bytes(hashlib.sha256(material).digest()[:4], "little")


def sample_worlds(view, rng: np.random.Generator) -> list[list[str]]:
    pool = [token for token, count in sorted(view.unseen.items()) for _ in range(int(count))]
    result = []
    for _ in range(128):
        indices = rng.choice(len(pool), size=view.opponent_rack_size, replace=False)
        result.append([pool[int(index)] for index in indices])
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=tuple(ROOT_FILES), required=True)
    parser.add_argument("--max-roots", type=int, default=0)
    args = parser.parse_args()
    roots_path, output = ROOT_FILES[args.split], OUT_FILES[args.split]
    if not roots_path.is_file() or output.exists():
        raise FileNotFoundError("M730 roots missing or one-shot label stream already exists")
    cohort = json.loads(roots_path.read_text(encoding="utf-8"))
    if cohort.get("experiment") != "M730" or cohort.get("split") != args.split:
        raise ValueError("M730 cohort identity mismatch")
    roots = cohort["roots"]
    limit = args.max_roots if args.max_roots > 0 else len(roots)
    if limit > len(roots):
        raise ValueError("requested more roots than frozen cohort")

    from scrabble_engine.agents import _rank_search_candidates
    from scrabble_engine.m692_public_data import deserialize_view
    from scrabble_engine.m730_symbolic import action_feature_rows
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.moves import generate_plays, notation
    from scrabble_engine.native_bridge import native_diagnostic_depth2_trial_value

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        raise FileExistsError(output)
    total_started = time.monotonic()
    all_calls = 0
    with output.open("x", encoding="utf-8", newline="\n") as stream:
        for index, row in enumerate(roots[:limit]):
            started = time.monotonic()
            view = deserialize_view(row["public_view"], lexicon)
            plays = generate_plays(view.board, view.rack, view.lexicon)
            actions = _rank_search_candidates(
                plays, view, candidates=12, candidate_pool="equity"
            )
            if len(actions) != 12 or len(plays) != row["legal_count"]:
                raise RuntimeError(f"M730 legal support/count mismatch at root {index}")
            features = action_feature_rows(view, actions)
            worlds = sample_worlds(view, world_rng(args.split, row))
            seed = trial_seed(args.split, row)
            values = [[] for _ in actions]
            calls = 0
            for action_index, move in enumerate(actions):
                for trial_index, rack in enumerate(worlds):
                    value = native_diagnostic_depth2_trial_value(
                        view, move, rack, seed=seed + trial_index,
                        transition="legal_state", reply_model="max_score",
                    )
                    if not np.isfinite(value):
                        raise RuntimeError("M730 native value is non-finite")
                    values[action_index].append(float(value))
                    calls += 1
                if time.monotonic() - started > MAX_ROOT_SECONDS:
                    raise TimeoutError(f"M730 root {index} exceeded {MAX_ROOT_SECONDS}s")
            result = {
                "experiment": "M730", "split": args.split,
                "source_seed": int(row["source_seed"]), "turn_index": int(row["turn_index"]),
                "root_sha256": row["root_sha256"], "bag_count": int(view.bag_count),
                "legal_count": len(plays), "candidate_count": len(actions),
                "candidate_notations": [notation(view.board, move) for move in actions],
                "candidate_features": features,
                "worlds": worlds,
                "trial_seed_base": seed,
                "action_trial_values": values,
                "action_mean_values": [float(np.mean(values_for_action)) for values_for_action in values],
                "calls": calls, "elapsed_seconds": time.monotonic() - started,
            }
            encoded = json.dumps(result, sort_keys=True, separators=(",", ":"))
            result["row_sha256"] = digest_bytes(encoded.encode())
            stream.write(json.dumps(result, sort_keys=True, separators=(",", ":")) + "\n")
            stream.flush()
            import os
            os.fsync(stream.fileno())
            all_calls += calls
            print(f"M730 {args.split}: roots={index+1}/{limit} calls={calls} elapsed={result['elapsed_seconds']:.2f}s", flush=True)

    print(json.dumps({
        "split": args.split, "roots_scored": limit, "calls": all_calls,
        "elapsed_seconds": time.monotonic() - total_started,
        "root_file_sha256": digest_bytes(roots_path.read_bytes()),
        "label_file_sha256": digest_bytes(output.read_bytes()),
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

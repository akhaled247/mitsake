"""Streaming M660 listwise policy training and validation selection."""
from __future__ import annotations

import argparse
import base64
import copy
import csv
import hashlib
import os
import hashlib
import json
import random
import sys
import time
import zipfile
from collections import Counter
from pathlib import Path

import numpy as np
import torch
from torch import nn

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.board import Board
from scrabble_engine.evaluate import leave_value
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import get_cached_lexicon
from scrabble_engine.macondo_move import parse_macondo_play_line
from scrabble_engine.moves import generate_exchanges, pass_move, tie_key
from scrabble_engine.native_bridge import native_list_plays
from scrabble_engine.rules import IllegalMove
from scrabble_engine.tiles import DISTRIBUTION, LETTERS, Tile
from scripts.m657_dataset import LEXICON_PATH, _features, _rack_tokens, _write_board

REPO = ROOT.parent
VAULT = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
M660_PREREG = VAULT / "M-660_factorized_action_policy_preregistration.md"
M660_AMENDMENT = VAULT / "M-660_implementation_freeze_amendment.md"
M660_SPLIT_AMENDMENT = VAULT / "M-660_fresh_validation_split_amendment.md"
M658_TRAIN = VAULT / "M-658_stage0_retry1_data"
M660_VALIDATION = VAULT / "M-660_validation_data"
TRAIN_START, TRAIN_COUNT = 20283228, 10000
VALIDATION_START, VALIDATION_COUNT = 20293828, 300


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def peak_working_set_bytes() -> int:
    if os.name == "nt":
        import psutil
        info = psutil.Process().memory_info()
        return int(getattr(info, "peak_wset", info.rss))
    import resource
    # Linux reports ru_maxrss in KiB.
    return int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024)


def domain_game_id(seed_id: int, domain: str) -> str:
    raw = hashlib.sha256(f"mitsake:{domain}:game-seed:{seed_id}".encode()).digest()
    return "seed:" + base64.urlsafe_b64encode(raw).decode().rstrip("=")


def validate_id_coverage(turn_path: Path, game_path: Path, start: int, count: int, domain: str) -> dict:
    expected = {domain_game_id(i, domain) for i in range(start, start + count)}
    with game_path.open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.reader(stream)
        header = next(reader, [])
        if not header or header[0] != "gameID":
            raise ValueError(f"bad game summary header: {game_path}")
        game_ids = [row[0] for row in reader if row]
    with turn_path.open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        if "gameID" not in (reader.fieldnames or []):
            raise ValueError(f"turn log has no gameID: {turn_path}")
        turn_ids = {row["gameID"] for row in reader}
    if len(game_ids) != count or len(set(game_ids)) != count or set(game_ids) != expected or turn_ids != expected:
        raise ValueError(f"exact group coverage mismatch for {turn_path}")
    return {"games": len(game_ids), "turn_game_ids": len(turn_ids)}


def source_hashes() -> dict[str, str]:
    paths = [Path(__file__).resolve(), ROOT / "scripts" / "m657_dataset.py",
             ROOT / "scripts" / "m660_colab_entry.py",
             ROOT / "README.md",
             ROOT / "scrabble_engine" / "factorized_value.py",
             ROOT / "scrabble_engine" / "native_bridge.py",
             ROOT / "scrabble_native" / "src" / "movegen.rs",
             ROOT / "scrabble_native" / "src" / "lib.rs", LEXICON_PATH,
             M660_PREREG, M660_AMENDMENT, M660_SPLIT_AMENDMENT]
    return {path.relative_to(REPO).as_posix(): sha256(path) for path in paths}


def create_freeze(path: Path, train_turns: Path, train_games: Path,
                  validation_turns: Path, validation_games: Path) -> None:
    if path.exists():
        raise FileExistsError(f"refusing to overwrite M660 training freeze: {path}")
    training = validate_id_coverage(train_turns, train_games, TRAIN_START, TRAIN_COUNT, "M658")
    validation = validate_id_coverage(validation_turns, validation_games,
                                      VALIDATION_START, VALIDATION_COUNT, "M660")
    manifest = {
        "experiment": "M660-factorized-action-policy", "status": "FROZEN_BEFORE_LABEL_READ",
        "source_sha256": source_hashes(),
        "input_sha256": {"training_turns": sha256(train_turns), "training_games": sha256(train_games),
                         "validation_turns": sha256(validation_turns), "validation_games": sha256(validation_games)},
        "group_integrity": {"training": training, "validation": validation},
        "training_allocation": "M658 pilot training-only; no final score/outcome target",
        "validation_allocation": "fresh M660 games; model selection only",
        "init_seeds": [66001, 66002, 66003], "pass_rng_seeds": [66001, 66002, 66003, 66004, 66005, 66006],
        "epochs": 6, "gpu_cap_seconds": 14400,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2))


def verify_freeze(path: Path, train_turns: Path, train_games: Path,
                  validation_turns: Path, validation_games: Path) -> dict:
    manifest = json.loads(path.read_text(encoding="utf-8"))
    if manifest.get("status") != "FROZEN_BEFORE_LABEL_READ":
        raise ValueError("M660 implementation/input freeze is absent or invalid")
    if source_hashes() != manifest["source_sha256"]:
        raise RuntimeError("M660 source hash differs from frozen manifest")
    inputs = {"training_turns": train_turns, "training_games": train_games,
              "validation_turns": validation_turns, "validation_games": validation_games}
    if {key: sha256(path) for key, path in inputs.items()} != manifest["input_sha256"]:
        raise RuntimeError("M660 input hash differs from frozen manifest")
    if validate_id_coverage(train_turns, train_games, TRAIN_START, TRAIN_COUNT, "M658") != manifest["group_integrity"]["training"]:
        raise RuntimeError("M658 training group coverage changed")
    if validate_id_coverage(validation_turns, validation_games, VALIDATION_START,
                            VALIDATION_COUNT, "M660") != manifest["group_integrity"]["validation"]:
        raise RuntimeError("M660 validation group coverage changed")
    return manifest


class FactorizedPolicyModel(nn.Module):
    """One shared root encoder and one scalar preference per legal action."""

    def __init__(self) -> None:
        super().__init__()
        self.board_projection = nn.Linear(85, 64)
        self.tile_id = nn.Embedding(27, 16)
        self.tile_projection = nn.Linear(18, 64)
        self.state_projection = nn.Linear(72, 64)
        self.cls = nn.Parameter(torch.zeros(1, 1, 64))
        self.position = nn.Parameter(torch.zeros(1, 254, 64))
        layer = nn.TransformerEncoderLayer(
            d_model=64, nhead=4, dim_feedforward=256, dropout=0.0,
            activation="gelu", batch_first=True, norm_first=True,
        )
        self.encoder = nn.TransformerEncoder(layer, num_layers=2, enable_nested_tensor=False)
        self.played_tile = nn.Embedding(27, 16)
        self.blank_flag = nn.Embedding(2, 8)
        self.action_head = nn.Sequential(
            nn.Linear(184, 128), nn.GELU(), nn.Linear(128, 64), nn.GELU(), nn.Linear(64, 1),
        )
        self.spatial_heads = nn.ModuleList(nn.Linear(64, 1) for _ in range(4))
        nn.init.normal_(self.cls, mean=0.0, std=0.02)
        nn.init.normal_(self.position, mean=0.0, std=0.02)

    def encode_root(self, planes, tile_counts, scalars):
        batch = planes.shape[0]
        ids = torch.arange(27, device=planes.device).unsqueeze(0).expand(batch, -1)
        tiles = self.tile_projection(torch.cat((self.tile_id(ids), tile_counts.float()), dim=-1))
        board = self.board_projection(planes.float())
        state = self.state_projection(scalars.float()).unsqueeze(1)
        encoded = self.encoder(torch.cat((self.cls.expand(batch, -1, -1), board, tiles, state), 1) + self.position)
        return encoded[:, 0], encoded[:, 1:226]

    def score_actions(self, root, squares, square_ids, letter_ids, blank_flags, action_features):
        ix = square_ids.clamp_min(0)
        context = squares[:, ix[0], :]
        placement_mask = (square_ids >= 0).unsqueeze(-1)
        context = (context * placement_mask).sum(2)
        tile_mask = (square_ids != -1).unsqueeze(-1)
        played = (self.played_tile(letter_ids.clamp_min(0)) * tile_mask).sum(2)
        blanks = (self.blank_flag(blank_flags.long()) * tile_mask).sum(2)
        joint = torch.cat((root[:, None, :].expand(-1, square_ids.shape[1], -1),
                           context, played, blanks, action_features), -1)
        return self.action_head(joint).squeeze(0).squeeze(-1)

    def spatial_logits(self, squares):
        return torch.stack([head(squares).squeeze(0).squeeze(-1) for head in self.spatial_heads])


def game_groups(path: Path):
    """Stream contiguous game groups; reject duplicate/reappearing game IDs."""
    seen: set[str] = set()
    with path.open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        required = {"playerID", "gameID", "turn", "rack", "play", "score", "totalscore", "tilesremaining"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f"turn log missing fields: {sorted(required - set(reader.fieldnames or []))}")
        group_id, rows = None, []
        for row in reader:
            current = row["gameID"]
            if group_id is not None and current != group_id:
                if group_id in seen:
                    raise ValueError(f"game rows are not contiguous: {group_id}")
                seen.add(group_id)
                yield group_id, rows
                rows = []
            group_id = current
            rows.append(row)
        if group_id is not None:
            if group_id in seen:
                raise ValueError(f"duplicate game: {group_id}")
            yield group_id, rows


def action_signature(move):
    if move.kind == "play":
        return ("play", move.placement_key(), move.score)
    if move.kind == "exchange":
        return ("exchange", tuple(sorted(move.exchange)))
    return ("pass",)


def make_action_tensors(view: PublicView, actions):
    n = len(actions)
    square_ids = np.full((1, n, 7), -1, dtype=np.int64)
    letter_ids = np.zeros((1, n, 7), dtype=np.int64)
    blank_flags = np.zeros((1, n, 7), dtype=np.int64)
    features = np.zeros((1, n, 32), dtype=np.float32)
    for i, move in enumerate(actions):
        if move.kind == "play":
            leave = _remaining(view.rack, move.placements)
            for j, p in enumerate(move.placements):
                square_ids[0, i, j] = p.row * 15 + p.col
                letter_ids[0, i, j] = LETTERS.index(p.letter)
                blank_flags[0, i, j] = int(p.is_blank)
            kind = 0
        elif move.kind == "exchange":
            leave = ["?" if t.is_blank else t.letter for t in view.rack]
            for letter in move.exchange:
                leave.remove(letter)
            kind = 1
            for j, letter in enumerate(move.exchange):
                square_ids[0, i, j] = -2
                letter_ids[0, i, j] = LETTERS.index(letter)
                blank_flags[0, i, j] = int(letter == "?")
        else:
            leave = ["?" if t.is_blank else t.letter for t in view.rack]
            kind = 2
        features[0, i, kind] = 1.0
        features[0, i, 3] = move.score / 100.0
        features[0, i, 4] = len(move.placements if move.kind == "play" else move.exchange) / 7.0
        for letter in leave:
            features[0, i, 5 + LETTERS.index(letter)] += 1 / 7.0
    return tuple(torch.from_numpy(a) for a in (square_ids, letter_ids, blank_flags, features))


def _remaining(rack, placements):
    pool = list(rack)
    for p in placements:
        match = next((i for i, t in enumerate(pool) if
                      (p.is_blank and t.is_blank) or
                      (not p.is_blank and not t.is_blank and t.letter == p.letter)), None)
        if match is None:
            raise IllegalMove("observed placement is not covered by rack")
        pool.pop(match)
    return ["?" if t.is_blank else t.letter for t in pool]


def reconstruct(rows, selected_ply: int, lexicon, *, all_turns=False):
    board, scores, zero_count = Board(), [0, 0], 0
    chosen = None
    output = []
    for ply, row in enumerate(rows):
        player_id = row["playerID"]
        actor = 0 if player_id in ("p1", "Player1", "player1") else 1 if player_id in ("p2", "Player2", "player2") else -1
        if actor < 0:
            raise ValueError(f"unexpected player ID {player_id!r}")
        rack = _rack_tokens(row["rack"])
        bag_count = int(row["tilesremaining"])
        unseen = Counter(DISTRIBUTION)
        for line in board.grid:
            for tile in line:
                if tile is not None:
                    unseen["?" if tile.is_blank else tile.letter] -= 1
        for tile in rack:
            unseen["?" if tile.is_blank else tile.letter] -= 1
        if any(v < 0 for v in unseen.values()):
            raise ValueError(f"tile inventory underflow at ply {ply}")
        unseen += Counter()
        if sum(unseen.values()) - bag_count not in range(8):
            raise ValueError(f"invalid public opponent-rack count at ply {ply}")
        move = parse_macondo_play_line(board, row["play"], lexicon)
        if move.score != int(row["score"]):
            raise ValueError(f"score replay mismatch at ply {ply}")
        if ply == selected_ply or all_turns:
            view = PublicView(board.copy(), tuple(rack), unseen.copy(),
                              sum(unseen.values()) - bag_count, bag_count,
                              tuple(scores), actor, lexicon, "wespa_double", zero_count)
            feature_start = time.perf_counter()
            planes, counts, scalars = _features(
                view.board, list(view.rack), view.unseen, list(view.scores), view.player,
                view.bag_count, ply, view.consecutive_zeros, view.lexicon,
            )
            root_feature_ms = (time.perf_counter() - feature_start) * 1000
            movegen_start = time.perf_counter()
            plays = native_list_plays(view.board, view.rack, lexicon)
            actions = plays + generate_exchanges(view.rack, view.bag_count) + [pass_move()]
            movegen_ms = (time.perf_counter() - movegen_start) * 1000
            sig = action_signature(move)
            matches = [i for i, action in enumerate(actions) if action_signature(action) == sig]
            if len(matches) != 1:
                raise ValueError(f"observed action missing or duplicated in complete legal support at ply {ply}")
            action_start = time.perf_counter()
            action_data = make_action_tensors(view, actions)
            target_map = np.zeros((4, 225), dtype=np.float32)
            for p in move.placements:
                square = p.row * 15 + p.col
                target_map[0, square] = 1.0
                if move.direction == "H":
                    target_map[1, square] = 1.0
                elif move.direction == "V":
                    target_map[2, square] = 1.0
                if p.is_blank:
                    target_map[3, square] = 1.0
            root_data = (torch.from_numpy(planes).float().unsqueeze(0),
                         torch.from_numpy(counts).float().unsqueeze(0),
                         torch.from_numpy(scalars).float().unsqueeze(0))
            action_feature_ms = (time.perf_counter() - action_start) * 1000
            stages = {"root_feature_ms": root_feature_ms, "move_generation_ms": movegen_ms,
                      "candidate_feature_ms": action_feature_ms}
            output.append((root_data, action_data, int(matches[0]), target_map,
                           view, actions, move, stages))
        _write_board(board, move)
        scores[actor] = int(row["totalscore"])
        zero_count = zero_count + 1 if move.score == 0 else 0
    if selected_ply >= len(rows):
        raise ValueError("selected turn outside game")
    return output if all_turns else output[0]


def sampled_examples(path: Path, seed: int, lexicon, *, all_turns=False):
    rng = random.Random(seed)
    n_games = 0
    for game_id, rows in game_groups(path):
        if not rows:
            continue
        if all_turns:
            items = reconstruct(rows, 0, lexicon, all_turns=True)
            for item in items:
                yield game_id, item
        else:
            ply = rng.randrange(len(rows))
            yield game_id, reconstruct(rows, ply, lexicon)
        n_games += 1
    if n_games == 0:
        raise ValueError(f"no games in {path}")


def forward_example(model, item, device):
    root_data, action_data, target, placement_map, *_ = item
    root_data = tuple(t.to(device) for t in root_data)
    action_data = tuple(t.to(device) for t in action_data)
    root, squares = model.encode_root(*root_data)
    logits = model.score_actions(root, squares, *action_data)
    spatial = model.spatial_logits(squares)
    target_t = torch.tensor([target], device=device)
    placement_t = torch.as_tensor(placement_map, device=device)
    loss = nn.functional.cross_entropy(logits.unsqueeze(0), target_t)
    loss = loss + 0.10 * nn.functional.binary_cross_entropy_with_logits(spatial, placement_t)
    return loss, logits, root, squares


def greedy_index(item):
    *_, view, actions, _chosen = item
    plays = [m for m in actions if m.kind == "play"]
    if plays:
        best = max(plays, key=lambda m: (m.score, leave_value(_remaining(view.rack, m.placements), lexicon_name=view.lexicon.name), tie_key(m)))
    else:
        from scrabble_engine.agents import _fallback_exchange
        best = _fallback_exchange(view)
    key = action_signature(best)
    return next(i for i, move in enumerate(actions) if action_signature(move) == key)


@torch.inference_mode()
def validation_metrics(model, examples, deadline):
    model = copy.deepcopy(model).to("cpu").eval()
    nll, correct, greedy_correct, counts, full_path_ms = [], 0, 0, [], []
    if not examples:
        raise ValueError("empty validation group set")
    warm_item = examples[0][1]
    with torch.inference_mode():
        for _ in range(5):
            if time.monotonic() >= deadline:
                raise TimeoutError("M660 GPU wall cap reached during validation warmup")
            root, squares = model.encode_root(*warm_item[0])
            model.score_actions(root, squares, *warm_item[1])
    for _game_id, item in examples:
        if time.monotonic() >= deadline:
            raise TimeoutError("M660 GPU wall cap reached during validation")
        root_data, action_data = item[0], item[1]
        start = time.perf_counter()
        root, squares = model.encode_root(*root_data)
        logits = model.score_actions(root, squares, *action_data)
        model_ms = (time.perf_counter() - start) * 1000
        target = item[2]
        if logits.shape != (len(item[5]),) or not torch.isfinite(logits).all():
            raise AssertionError("validation did not receive one finite logit per complete legal action")
        nll.append(float(nn.functional.cross_entropy(logits.unsqueeze(0), torch.tensor([target])).cpu()))
        correct += int(int(logits.argmax().cpu()) == target)
        greedy_correct += int(greedy_index(item) == target)
        counts.append(len(item[5]))
        full_path_ms.append(sum(item[7].values()) + model_ms)
    return {"n": len(nll), "nll": float(np.mean(nll)),
            "top1": correct / max(1, len(nll)), "greedy_top1": greedy_correct / max(1, len(nll)),
            "mean_legal_actions": float(np.mean(counts)),
            "full_path_ms_p95": float(np.percentile(full_path_ms, 95)),
            "full_path_ms_max": float(max(full_path_ms)),
            "full_path_ms_p50": float(np.percentile(full_path_ms, 50)),
            "peak_working_set_bytes": peak_working_set_bytes()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("freeze", "train"))
    parser.add_argument("--train-turns", type=Path, required=True)
    parser.add_argument("--train-games", type=Path, required=True)
    parser.add_argument("--validation-turns", type=Path, required=True)
    parser.add_argument("--validation-games", type=Path, required=True)
    parser.add_argument("--freeze-json", type=Path, default=VAULT / "M-660_training_freeze_v10.json")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--cap-seconds", type=float, default=14400.0)
    parser.add_argument("--epochs", type=int, default=6)
    parser.add_argument("--init-seeds", type=int, nargs="+", default=[66001, 66002, 66003])
    args = parser.parse_args()
    if args.mode == "freeze":
        create_freeze(args.freeze_json, args.train_turns, args.train_games,
                      args.validation_turns, args.validation_games)
        return
    if args.output_dir is None:
        raise ValueError("--output-dir is required for training")
    freeze_manifest = verify_freeze(args.freeze_json, args.train_turns, args.train_games,
                                    args.validation_turns, args.validation_games)
    if not torch.cuda.is_available():
        raise RuntimeError("M660 preregisters one T4; refusing CPU fallback")
    if args.epochs != 6 or args.init_seeds != [66001, 66002, 66003]:
        raise ValueError("training schedule differs from M660 preregistration")
    if args.cap_seconds != 14400.0:
        raise ValueError("GPU cap differs from the frozen M660 preregistration")
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    if hasattr(torch.backends, "cudnn"):
        torch.backends.cudnn.deterministic = True
    device = torch.device("cuda")
    lexicon = get_cached_lexicon(str(LEXICON_PATH))
    args.output_dir.mkdir(parents=True, exist_ok=False)
    start_time = time.monotonic()
    deadline = start_time + args.cap_seconds
    validation = list(sampled_examples(args.validation_turns, 66001, lexicon))
    if len(validation) != 300 or len({g for g, _ in validation}) != 300:
        raise ValueError("validation must yield one sampled root for each of 300 unique games")
    init_results = []
    for init_seed in args.init_seeds:
        random.seed(init_seed); np.random.seed(init_seed); torch.manual_seed(init_seed); torch.cuda.manual_seed_all(init_seed)
        model = FactorizedPolicyModel().to(device)
        optimizer = torch.optim.AdamW(model.parameters(), lr=3e-4, weight_decay=1e-4)
        pass_rows = []
        best_nll, best_epoch, best_path = float("inf"), 0, None
        for epoch in range(1, 7):
            model.train()
            train_losses, n_train = [], 0
            for _game_id, item in sampled_examples(args.train_turns, 66000 + epoch, lexicon):
                if time.monotonic() >= deadline:
                    break
                optimizer.zero_grad(set_to_none=True)
                loss, _logits, _root, _squares = forward_example(model, item, device)
                if not torch.isfinite(loss):
                    raise FloatingPointError("nonfinite training loss")
                loss.backward()
                optimizer.step()
                train_losses.append(float(loss.detach().cpu())); n_train += 1
            val = validation_metrics(model, validation, deadline)
            row = {"epoch": epoch, "train_examples": n_train,
                   "train_loss": float(np.mean(train_losses)) if train_losses else None,
                   "validation": val, "elapsed_seconds": time.monotonic() - start_time}
            pass_rows.append(row)
            progress = {"status": "RUNNING", "current_init": init_seed,
                        "completed_epoch": epoch, "init_results": init_results,
                        "current_pass": pass_rows, "elapsed_seconds": time.monotonic() - start_time,
                        "peak_gpu_bytes": torch.cuda.max_memory_allocated()}
            (args.output_dir / "progress.json").write_text(json.dumps(progress, indent=2) + "\n", encoding="utf-8")
            print(json.dumps({"init_seed": init_seed, **row}), flush=True)
            latest = args.output_dir / f"latest_{init_seed}.pt"
            torch.save({"model": model.state_dict(), "optimizer": optimizer.state_dict(),
                        "epoch": epoch, "init_seed": init_seed, "pass_rows": pass_rows}, latest)
            if val["nll"] < best_nll:
                best_nll, best_epoch = val["nll"], epoch
                best_path = args.output_dir / f"best_{init_seed}.pt"
                torch.save({"model": model.state_dict(), "epoch": epoch, "init_seed": init_seed}, best_path)
            if time.monotonic() >= deadline or n_train != 10000:
                break
        init_results.append({"init_seed": init_seed, "best_epoch": best_epoch,
                             "best_validation_nll": best_nll if best_path else None,
                             "checkpoint": best_path.name if best_path else None,
                             "passes": pass_rows})
        (args.output_dir / "progress.json").write_text(json.dumps({
            "status": "INCOMPLETE" if time.monotonic() >= deadline else "RUNNING",
            "init_results": init_results, "elapsed_seconds": time.monotonic() - start_time,
            "peak_gpu_bytes": torch.cuda.max_memory_allocated(),
        }, indent=2) + "\n", encoding="utf-8")
        if time.monotonic() >= deadline:
            break
    eligible = [x for x in init_results if x["best_epoch"] and x["checkpoint"]]
    selected = min(eligible, key=lambda x: (x["best_validation_nll"], x["init_seed"])) if eligible else None
    status = "INCOMPLETE" if time.monotonic() >= deadline or len(init_results) != 3 or any(
        len(x["passes"]) != 6 or any(r["train_examples"] != 10000 for r in x["passes"]) for x in init_results
    ) else "COMPLETE"
    if status == "COMPLETE" and selected:
        selected_source = args.output_dir / selected["checkpoint"]
        (args.output_dir / "selected_checkpoint.json").write_text(json.dumps({
            "status": "FROZEN_AFTER_VALIDATION", "init_seed": selected["init_seed"],
            "epoch": selected["best_epoch"], "validation_nll": selected["best_validation_nll"],
            "checkpoint": selected_source.name,
            "checkpoint_sha256": hashlib.sha256(selected_source.read_bytes()).hexdigest(),
        }, indent=2) + "\n", encoding="utf-8")
    result = {"status": status, "init_results": init_results,
              "selected_init": selected["init_seed"] if selected else None,
              "selected_epoch": selected["best_epoch"] if selected else None,
              "elapsed_seconds": time.monotonic() - start_time,
              "peak_gpu_bytes": torch.cuda.max_memory_allocated(),
              "training_games": 10000, "validation_games": 300,
              "outcome_labels_used": False,
              "freeze_sha256": sha256(args.freeze_json)}
    (args.output_dir / "training_result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    bundle_path = args.output_dir / "training_output_bundle.zip"
    with zipfile.ZipFile(bundle_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for file in sorted(args.output_dir.iterdir()):
            if file.is_file() and file != bundle_path:
                archive.write(file, file.name)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

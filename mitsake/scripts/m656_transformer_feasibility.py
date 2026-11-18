"""One-shot synthetic resource pilot for the M656 shared transformer.

No Scrabble data or model weights are read. Intended to run on a requested
Colab T4 according to M-656_transformer_feasibility_preregistration.md.
"""

from __future__ import annotations

import hashlib
import json
import math
import platform
import time
from pathlib import Path

import torch
from torch import nn
from torch.nn import functional as F


SEED = 65601
BATCH = 32
BOARD_TOKENS = 225
TILE_TOKENS = 27
TOKEN_DIM = 192
HEADS = 6
LAYERS = 8
FEEDFORWARD = 768
TRAIN_WARMUP = 100
TRAIN_STEPS = 1_000
INFER_WARMUP = 20
INFER_STEPS = 100
INFER_BATCH = 50


class SquareTokenNet(nn.Module):
    def __init__(self, spatial: bool) -> None:
        super().__init__()
        self.spatial = spatial
        self.board_projection = nn.Linear(85, TOKEN_DIM)
        self.tile_projection = nn.Linear(2, TOKEN_DIM)
        self.state_projection = nn.Linear(72, TOKEN_DIM)
        self.summary = nn.Parameter(torch.zeros(1, 1, TOKEN_DIM))
        self.position = nn.Parameter(torch.zeros(1, 1 + BOARD_TOKENS + TILE_TOKENS + 1, TOKEN_DIM))
        layer = nn.TransformerEncoderLayer(
            d_model=TOKEN_DIM,
            nhead=HEADS,
            dim_feedforward=FEEDFORWARD,
            dropout=0.0,
            activation="gelu",
            batch_first=True,
            norm_first=True,
        )
        self.encoder = nn.TransformerEncoder(layer, num_layers=LAYERS, enable_nested_tensor=False)
        self.value_head = nn.Linear(TOKEN_DIM, 3)
        if spatial:
            self.spatial_heads = nn.ModuleList(nn.Linear(TOKEN_DIM, 1) for _ in range(4))
        else:
            self.spatial_heads = nn.ModuleList()
        nn.init.normal_(self.summary, std=0.02)
        nn.init.normal_(self.position, std=0.02)

    def forward(
        self, board: torch.Tensor, tiles: torch.Tensor, state: torch.Tensor
    ) -> tuple[torch.Tensor, tuple[torch.Tensor, ...]]:
        batch = board.shape[0]
        summary = self.summary.expand(batch, -1, -1)
        game = self.state_projection(state).unsqueeze(1)
        tokens = torch.cat(
            (summary, self.board_projection(board), self.tile_projection(tiles), game), dim=1
        )
        encoded = self.encoder(tokens + self.position)
        value_logits = self.value_head(encoded[:, 0])
        board_features = encoded[:, 1 : 1 + BOARD_TOKENS]
        spatial_logits = tuple(head(board_features).squeeze(-1) for head in self.spatial_heads)
        return value_logits, spatial_logits


def _make_batch(device: torch.device, generator: torch.Generator) -> tuple[torch.Tensor, ...]:
    board = torch.randn(BATCH, BOARD_TOKENS, 85, generator=generator, device="cpu").to(device)
    tiles = torch.randn(BATCH, TILE_TOKENS, 2, generator=generator, device="cpu").to(device)
    state = torch.randn(BATCH, 72, generator=generator, device="cpu").to(device)
    value = torch.randint(0, 3, (BATCH,), generator=generator, device="cpu").to(device)
    square_targets = tuple(
        torch.randint(0, 2, (BATCH, BOARD_TOKENS), generator=generator, device="cpu")
        .to(device)
        .float()
        for _ in range(4)
    )
    return board, tiles, state, value, *square_targets


def _finite_tensors(model: nn.Module) -> bool:
    return all(
        parameter.grad is None or bool(torch.isfinite(parameter.grad).all().item())
        for parameter in model.parameters()
    )


def _train_arm(spatial: bool, batches: tuple[tuple[torch.Tensor, ...], ...], device: torch.device) -> dict:
    torch.manual_seed(SEED)
    model = SquareTokenNet(spatial).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-4)
    scaler = torch.amp.GradScaler("cuda")
    torch.cuda.reset_peak_memory_stats(device)
    torch.cuda.synchronize(device)
    started = time.perf_counter()
    final_loss = math.nan
    finite_gradients = True
    total = TRAIN_WARMUP + TRAIN_STEPS
    for step in range(total):
        batch = batches[step % len(batches)]
        board, tiles, state, value_target, *square_targets = batch
        optimizer.zero_grad(set_to_none=True)
        with torch.autocast(device_type="cuda", dtype=torch.float16):
            value_logits, square_logits = model(board, tiles, state)
            loss = F.cross_entropy(value_logits.float(), value_target)
            if spatial:
                for prediction, target in zip(square_logits, square_targets, strict=True):
                    loss = loss + 0.15 * F.binary_cross_entropy_with_logits(prediction.float(), target)
        scaler.scale(loss).backward()
        if step == total - 1:
            finite_gradients = _finite_tensors(model)
        scaler.step(optimizer)
        scaler.update()
        final_loss = float(loss.detach().float().item())
        if step + 1 == TRAIN_WARMUP:
            torch.cuda.synchronize(device)
            started = time.perf_counter()
    torch.cuda.synchronize(device)
    elapsed = time.perf_counter() - started
    if step >= TRAIN_WARMUP and not math.isfinite(final_loss):
        raise RuntimeError("nonfinite final loss")
    return {
        "spatial": spatial,
        "parameters": sum(parameter.numel() for parameter in model.parameters()),
        "timed_steps": TRAIN_STEPS,
        "timed_examples": TRAIN_STEPS * BATCH,
        "timed_seconds": elapsed,
        "examples_per_second": TRAIN_STEPS * BATCH / elapsed,
        "final_loss": final_loss,
        "finite_gradients": finite_gradients,
        "peak_memory_bytes": torch.cuda.max_memory_allocated(device),
        "model": model,
    }


def _inference_latency(model: nn.Module, device: torch.device) -> dict:
    generator = torch.Generator(device="cpu").manual_seed(SEED + 1)
    board = torch.randn(INFER_BATCH, BOARD_TOKENS, 85, generator=generator).to(device)
    tiles = torch.randn(INFER_BATCH, TILE_TOKENS, 2, generator=generator).to(device)
    state = torch.randn(INFER_BATCH, 72, generator=generator).to(device)
    model.eval()
    with torch.inference_mode():
        for _ in range(INFER_WARMUP):
            with torch.autocast(device_type="cuda", dtype=torch.float16):
                output, spatial = model(board, tiles, state)
        torch.cuda.synchronize(device)
        durations = []
        for _ in range(INFER_STEPS):
            started = time.perf_counter()
            with torch.autocast(device_type="cuda", dtype=torch.float16):
                output, spatial = model(board, tiles, state)
            torch.cuda.synchronize(device)
            durations.append((time.perf_counter() - started) * 1000.0)
    if not bool(torch.isfinite(output).all().item()) or any(
        not bool(torch.isfinite(item).all().item()) for item in spatial
    ):
        raise RuntimeError("nonfinite inference output")
    durations.sort()
    return {
        "batch": INFER_BATCH,
        "steps": INFER_STEPS,
        "p50_ms": durations[(len(durations) - 1) // 2],
        "p95_ms": durations[math.ceil(0.95 * len(durations)) - 1],
        "finite_outputs": True,
    }


def main() -> None:
    if not torch.cuda.is_available():
        raise RuntimeError("a CUDA GPU is required; CPU substitution is forbidden")
    device = torch.device("cuda:0")
    torch.set_num_threads(4)
    generator = torch.Generator(device="cpu").manual_seed(SEED)
    batches = (_make_batch(device, generator), _make_batch(device, generator))

    control = _train_arm(False, batches, device)
    treatment = _train_arm(True, batches, device)
    control_inference = _inference_latency(control.pop("model"), device)
    treatment_inference = _inference_latency(treatment.pop("model"), device)
    control_rate = control["examples_per_second"]
    treatment_rate = treatment["examples_per_second"]
    treatment["throughput_ratio_to_control"] = treatment_rate / control_rate
    treatment["feasibility_gates"] = {
        "throughput_ge_500_examples_per_second": treatment_rate >= 500.0,
        "throughput_ratio_ge_0_8": treatment_rate / control_rate >= 0.8,
        "inference_p95_le_100ms_per_50_states": treatment_inference["p95_ms"] <= 100.0,
        "peak_memory_lt_14_gib": treatment["peak_memory_bytes"] < 14 * 1024**3,
    }

    script_path = Path(
        globals().get("__file__", "/content/m656_transformer_feasibility.py")
    ).resolve()
    result = {
        "experiment": "M656_transformer_feasibility",
        "scope": "synthetic resource feasibility only; no Scrabble strength or learning inference",
        "seed": SEED,
        "torch_version": torch.__version__,
        "python": platform.python_version(),
        "gpu": torch.cuda.get_device_name(device),
        "gpu_total_memory_bytes": torch.cuda.get_device_properties(device).total_memory,
        "architecture": {
            "sequence_length": 1 + BOARD_TOKENS + TILE_TOKENS + 1,
            "token_dim": TOKEN_DIM,
            "heads": HEADS,
            "layers": LAYERS,
            "feedforward_dim": FEEDFORWARD,
            "batch_size": BATCH,
            "amp": "float16",
        },
        "control": control,
        "treatment": treatment,
        "inference": {"control": control_inference, "treatment": treatment_inference},
        "source_sha256": hashlib.sha256(script_path.read_bytes()).hexdigest(),
    }
    output_path = Path("/content/m656_transformer_feasibility.json")
    output_path.write_text(json.dumps(result, indent=2, sort_keys=True), encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))
    print(f"OUTPUT_JSON={output_path}")


if __name__ == "__main__":
    main()

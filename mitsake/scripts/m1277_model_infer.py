"""Batch Macondo value-net inference for the local M1277 research runner."""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np
import onnxruntime as ort


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--threads", type=int, default=8)
    parser.add_argument("--check-parity", action="store_true")
    args = parser.parse_args()
    source = json.loads(args.input.read_text(encoding="utf-8"))
    groups = source["positions"]

    options = ort.SessionOptions()
    options.intra_op_num_threads = args.threads
    options.inter_op_num_threads = 1
    options.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
    session = ort.InferenceSession(
        str(args.model), sess_options=options, providers=["CPUExecutionProvider"]
    )
    values: list[dict[str, object]] = []
    for group in groups:
        features = group["features"]
        batch = len(features)
        boards = np.zeros((batch, 85, 15, 15), dtype=np.float32)
        scalars = np.empty((batch, 72), dtype=np.float32)
        for row_index, item in enumerate(features):
            active = item["planes"]
            if len(active) != len(set(active)) or any(
                not isinstance(index, int) or index < 0 or index >= 85 * 225
                for index in active
            ):
                raise ValueError("invalid sparse Macondo board-plane indices")
            for flat_index in active:
                plane, square = divmod(flat_index, 225)
                row, col = divmod(square, 15)
                boards[row_index, plane, row, col] = 1.0
            scalar_row = item["scalars"]
            if len(scalar_row) != 72:
                raise ValueError("Macondo feature row must contain 72 scalars")
            scalars[row_index] = scalar_row
        start = time.perf_counter()
        output = session.run(None, {"board": boards, "scalars": scalars})
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        names = [item.name for item in session.get_outputs()]
        if "value" not in names:
            raise ValueError(f"model has no value output: {names}")
        value = np.asarray(output[names.index("value")]).reshape(-1)
        if len(value) != batch or not np.isfinite(value).all():
            raise ValueError("invalid model value output")
        result = {
            "position_id": group["position_id"],
            "value": [float(item) for item in value],
            "inference_ms": elapsed_ms,
        }
        if args.check_parity:
            singleton_values = []
            for row_index in range(batch):
                one = session.run(None, {
                    "board": boards[row_index:row_index + 1],
                    "scalars": scalars[row_index:row_index + 1],
                })
                singleton_values.append(float(np.asarray(one[names.index("value")]).reshape(-1)[0]))
            result["max_batch_single_value_delta"] = float(
                np.max(np.abs(np.asarray(singleton_values, dtype=np.float32) - value))
            )
        values.append(result)
    args.output.write_text(json.dumps(values, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

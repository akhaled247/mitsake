"""Compact root-context plus action-delta value model for M659 feasibility."""
from __future__ import annotations

import torch
from torch import nn


class FactorizedValueModel(nn.Module):
    """Encode one Scrabble root once, then score its complete legal action set."""

    def __init__(self) -> None:
        super().__init__()
        self.board_projection = nn.Linear(85, 64)
        self.tile_id = nn.Embedding(27, 16)
        self.tile_projection = nn.Linear(18, 64)
        self.state_projection = nn.Linear(72, 64)
        self.cls = nn.Parameter(torch.zeros(1, 1, 64))
        self.position = nn.Parameter(torch.zeros(1, 254, 64))
        layer = nn.TransformerEncoderLayer(
            d_model=64,
            nhead=4,
            dim_feedforward=256,
            dropout=0.0,
            activation="gelu",
            batch_first=True,
            norm_first=True,
        )
        self.encoder = nn.TransformerEncoder(layer, num_layers=2, enable_nested_tensor=False)
        # Pool the sparse action's seven tile slots into one candidate vector.
        self.played_tile = nn.Embedding(27, 16)
        self.blank_flag = nn.Embedding(2, 8)
        action_width = 64 + 64 + 16 + 8 + 32
        self.action_head = nn.Sequential(
            nn.Linear(action_width, 128), nn.GELU(),
            nn.Linear(128, 64), nn.GELU(), nn.Linear(64, 3),
        )
        self.spatial_heads = nn.ModuleList(nn.Linear(64, 1) for _ in range(4))
        nn.init.normal_(self.cls, mean=0.0, std=0.02)
        nn.init.normal_(self.position, mean=0.0, std=0.02)

    def encode_root(
        self,
        board_planes: torch.Tensor,
        tile_counts: torch.Tensor,
        scalars: torch.Tensor,
    ) -> tuple[torch.Tensor, torch.Tensor]:
        batch = board_planes.shape[0]
        ids = torch.arange(27, device=board_planes.device).unsqueeze(0).expand(batch, -1)
        tile_tokens = self.tile_projection(torch.cat((self.tile_id(ids), tile_counts.float()), dim=-1))
        square_tokens = self.board_projection(board_planes.float())
        state_token = self.state_projection(scalars.float()).unsqueeze(1)
        tokens = torch.cat((self.cls.expand(batch, -1, -1), square_tokens, tile_tokens, state_token), dim=1)
        encoded = self.encoder(tokens + self.position)
        return encoded[:, 0], encoded[:, 1:226]

    def score_actions(
        self,
        root_context: torch.Tensor,
        square_context: torch.Tensor,
        square_indices: torch.Tensor,
        letter_ids: torch.Tensor,
        blank_flags: torch.Tensor,
        action_features: torch.Tensor,
    ) -> torch.Tensor:
        """Return W/D/L logits in the same order as the complete legal action list."""
        # Inputs have a leading root batch dimension of one and action dimension N.
        indices = square_indices.clamp_min(0)
        gathered = square_context[:, indices[0], :]
        placement_mask = (square_indices >= 0).unsqueeze(-1)
        gathered = (gathered * placement_mask).sum(dim=2)
        # -2 marks a physical exchanged tile; -1 marks a padding slot.
        tile_mask = (square_indices != -1).unsqueeze(-1)
        letters = self.played_tile(letter_ids.clamp_min(0))
        blanks = self.blank_flag(blank_flags.long())
        letters = (letters * tile_mask).sum(dim=2)
        blanks = (blanks * tile_mask).sum(dim=2)
        action = torch.cat((
            root_context[:, None, :].expand(-1, square_indices.shape[1], -1),
            gathered,
            letters,
            blanks,
            action_features,
        ), dim=-1)
        return self.action_head(action).squeeze(0)

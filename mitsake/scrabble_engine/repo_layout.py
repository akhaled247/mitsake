"""Repository layout: engine package vs agent vault (split at repo root)."""

from __future__ import annotations

from pathlib import Path

ENGINE_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = ENGINE_ROOT.parent
AI_VAULT_ROOT = REPO_ROOT / "ai-vault-scrabble" / "AI_Vault"


def vault_path(*parts: str) -> Path:
    """Path under ``ai-vault-scrabble/AI_Vault/``."""
    return AI_VAULT_ROOT.joinpath(*parts)

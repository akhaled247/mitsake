"""Trie lexicon. Words are uppercase A–Z, length 2 through 15."""

from __future__ import annotations

from pathlib import Path


class TrieNode:
    __slots__ = ("children", "terminal")

    def __init__(self) -> None:
        self.children: dict[str, TrieNode] = {}
        self.terminal: bool = False


class Lexicon:
    def __init__(self, words: list[str] | set[str], *, name: str = "memory", path: str | None = None) -> None:
        self.name = name
        self.path = path
        self.words: set[str] = set()
        self.root = TrieNode()
        for word in words:
            self.add(word)

    def add(self, word: str) -> None:
        cleaned = word.strip().upper()
        if not 2 <= len(cleaned) <= 15 or not cleaned.isalpha():
            return
        self.words.add(cleaned)
        node = self.root
        for ch in cleaned:
            nxt = node.children.get(ch)
            if nxt is None:
                nxt = TrieNode()
                node.children[ch] = nxt
            node = nxt
        node.terminal = True

    def contains(self, word: str) -> bool:
        return word in self.words

    def __len__(self) -> int:
        return len(self.words)


def load_wordlist(path: str | Path) -> Lexicon:
    file_path = Path(path)
    words: list[str] = []
    with file_path.open(encoding="utf-8") as handle:
        for line in handle:
            word = line.strip().upper()
            if 2 <= len(word) <= 15 and word.isalpha():
                words.append(word)
    if not words:
        raise ValueError(f"no usable words in {file_path}")
    return Lexicon(words, name=file_path.stem, path=str(file_path))


def default_lexicon_path() -> Path:
    return Path(__file__).resolve().parent.parent / "lexicons" / "enable1.txt"

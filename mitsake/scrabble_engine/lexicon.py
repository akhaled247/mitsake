"""Trie lexicon. Words are uppercase A–Z, length 2 through 15."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from .tiles import LETTERS

_ALL_LETTERS_MASK = (1 << 26) - 1
_cache_token_source = 0


class TrieNode:
    __slots__ = ("children", "terminal", "edges")

    def __init__(self) -> None:
        self.children: dict[str, TrieNode] = {}
        self.terminal: bool = False
        self.edges: tuple[tuple[str, TrieNode], ...] = ()


class Lexicon:
    def __init__(self, words: list[str] | set[str], *, name: str = "memory", path: str | None = None) -> None:
        self.name = name
        self.path = path
        self.words: set[str] = set()
        self.root = TrieNode()
        self._cache_token: int | None = None
        for word in words:
            self._insert(word, update_edges=False)
        _finalize_trie(self.root)

    def add(self, word: str) -> None:
        """Update both traversal forms and invalidate caches on actual changes."""
        self._insert(word, update_edges=True)

    def _insert(self, word: str, *, update_edges: bool) -> None:
        raw = word.strip()
        if not 2 <= len(raw) <= 15 or not raw.isascii() or not raw.isalpha():
            return
        cleaned = raw.upper()
        if cleaned in self.words:
            return
        self.words.add(cleaned)
        node = self.root
        for ch in cleaned:
            nxt = node.children.get(ch)
            if nxt is None:
                nxt = TrieNode()
                node.children[ch] = nxt
                if update_edges:
                    node.edges = tuple(sorted(node.children.items()))
            node = nxt
        node.terminal = True
        self._cache_token = None

    def contains(self, word: str) -> bool:
        return word in self.words

    def cache_token(self) -> int:
        """Stable for one word-set generation, never recycled across objects.

        ``id(self)`` is not safe: CPython can recycle the id of a dead lexicon
        into the next one, and a cache keyed by that id then keeps the old trie
        or the old cross masks.
        """
        global _cache_token_source
        token = getattr(self, "_cache_token", None)
        if token is None:
            _cache_token_source += 1
            token = _cache_token_source
            self._cache_token = token
        return token

    def cross_letter_mask(self, prefix: str, suffix: str) -> int:
        """Bitmask of letters A–Z legal on a cross-word through prefix + ? + suffix.

        When there is no perpendicular word yet (both empty), every letter is allowed.
        """
        if not prefix and not suffix:
            return _ALL_LETTERS_MASK
        node = self.root
        for ch in prefix:
            node = node.children.get(ch)
            if node is None:
                return 0
        length = len(prefix) + len(suffix)
        mask = 0
        for index, letter in enumerate(LETTERS):
            child = node.children.get(letter)
            if child is None:
                continue
            cursor = child
            for ch in suffix:
                cursor = cursor.children.get(ch)
                if cursor is None:
                    break
            else:
                if cursor.terminal and length + 1 >= 2:
                    mask |= 1 << index
        return mask

    def __len__(self) -> int:
        return len(self.words)


def _finalize_trie(node: TrieNode) -> None:
    """Sorted child edges for faster traversal than dict.items() in hot loops."""
    node.edges = tuple(sorted(node.children.items()))
    for _, child in node.edges:
        _finalize_trie(child)


def serialize_trie_for_native(root: TrieNode) -> bytes:
    """Packed trie for the EX-008 Rust prototype (little-endian, DFS node order)."""
    import struct

    nodes: list[tuple[bool, list[tuple[int, int]]]] = []

    def build(node: TrieNode) -> int:
        idx = len(nodes)
        nodes.append((False, []))
        edges: list[tuple[int, int]] = []
        for letter, child in node.edges:
            letter_idx = ord(letter) - 65
            edges.append((letter_idx, build(child)))
        nodes[idx] = (node.terminal, edges)
        return idx

    build(root)
    buf = bytearray()
    buf.extend(struct.pack("<I", len(nodes)))
    for terminal, edges in nodes:
        buf.append(1 if terminal else 0)
        buf.append(len(edges))
        for letter_idx, child_idx in edges:
            buf.append(letter_idx)
            buf.extend(struct.pack("<I", child_idx))
    return bytes(buf)


def load_wordlist(path: str | Path) -> Lexicon:
    """Load a user-supplied word list. Does not vendor or fetch CSW24.

    Lines are stripped and uppercased. Duplicates collapse. Tokens that are
    not 2–15 letters A–Z are skipped. The file must be UTF-8.
    """
    file_path = Path(path)
    if not file_path.is_file():
        raise ValueError(f"lexicon file not found: {file_path}")
    try:
        text = file_path.read_text(encoding="utf-8")
    except UnicodeDecodeError as error:
        raise ValueError(f"lexicon {file_path} is not valid UTF-8: {error}") from error
    words: list[str] = []
    for line in text.splitlines():
        word = line.strip()
        if 2 <= len(word) <= 15 and word.isascii() and word.isalpha():
            words.append(word.upper())
    if not words:
        raise ValueError(f"no usable words in {file_path}")
    return Lexicon(words, name=file_path.stem, path=str(file_path))


def default_lexicon_path() -> Path:
    return Path(__file__).resolve().parent.parent / "lexicons" / "nwl23.txt"


def get_cached_lexicon(path: str) -> Lexicon:
    """Load a word list once per resolved path, size, and mtime."""
    file_path = Path(path).resolve()
    stat = file_path.stat()
    return _load_cached(str(file_path), stat.st_mtime_ns, stat.st_size)


@lru_cache(maxsize=4)
def _load_cached(path: str, mtime_ns: int, size: int) -> Lexicon:
    del mtime_ns, size
    return load_wordlist(path)

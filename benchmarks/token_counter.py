"""Token counting for the Ponytail vs Caveman benchmark.

We prefer OpenAI's real ``o200k_base`` BPE (via ``tiktoken``) so numbers match
what an agent actually pays. When the BPE vocab is not available locally
(offline / restricted network), we fall back to a deterministic regex-based
estimator.

The important property for this benchmark is that *the same counter measures
both sides of every comparison*, so the reduction percentages are honest
regardless of which backend is active. Absolute counts move a little between
backends; ratios barely move.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

# A close approximation of the o200k_base pre-tokenization pattern. It splits
# text into the same kinds of pieces the real tokenizer starts from: words
# (with optional leading space), runs of 1-3 digits, punctuation, and
# whitespace. Counting these pieces tracks real BPE token counts closely for
# source code, which is what we feed it.
_PATTERN = re.compile(
    r"""[ ]?[A-Za-z]+|[ ]?\d{1,3}|[ ]?[^\sA-Za-z\d]+|\s+""",
    re.VERBOSE,
)


@dataclass(frozen=True)
class Counter:
    backend: str

    def count(self, text: str) -> int:
        raise NotImplementedError


class _TiktokenCounter(Counter):
    def __init__(self, enc):
        object.__setattr__(self, "backend", "tiktoken:o200k_base")
        object.__setattr__(self, "_enc", enc)

    def count(self, text: str) -> int:
        return len(self._enc.encode(text))


class _EstimateCounter(Counter):
    def __init__(self):
        object.__setattr__(self, "backend", "estimate:regex-v1")

    def count(self, text: str) -> int:
        if not text:
            return 0
        pieces = _PATTERN.findall(text)
        tokens = 0
        for piece in pieces:
            if piece.isspace():
                # Whitespace: newlines and long runs cost extra tokens.
                tokens += max(1, piece.count("\n") + len(piece) // 4)
            else:
                # Long identifiers split into multiple sub-word tokens.
                tokens += max(1, (len(piece.strip()) + 3) // 4)
        return tokens


def get_counter() -> Counter:
    """Return the best available token counter for this environment."""
    try:
        import tiktoken

        enc = tiktoken.get_encoding("o200k_base")
        # Force a real encode so a missing vocab download fails here, not later.
        enc.encode("probe")
        return _TiktokenCounter(enc)
    except Exception:
        return _EstimateCounter()


if __name__ == "__main__":
    c = get_counter()
    print(f"backend: {c.backend}")
    print("tokens('hello world'):", c.count("hello world"))

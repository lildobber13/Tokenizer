from __future__ import annotations

from dataclasses import dataclass
from typing import Literal
import re

CompressionMode = Literal["summarize", "rules"]


@dataclass
class CompressionResult:
    original_chars: int
    original_tokens_est: int
    compressed_chars: int
    compressed_tokens_est: int
    text: str


def estimate_tokens(text: str, model_profile: Literal["generic"] = "generic") -> int:
    """
    Rough token estimate.

    For many English texts, ~4 characters ≈ 1 token.
    This keeps it simple and model-agnostic.
    """
    chars = len(text)
    return max(1, chars // 4)


def compress_text(
    text: str,
    mode: CompressionMode,
    target_tokens: int | None = None,
) -> CompressionResult:
    original_chars = len(text)
    original_tokens_est = estimate_tokens(text)

    if mode == "summarize":
        compressed = _compress_summarize(text, target_tokens)
    elif mode == "rules":
        compressed = _compress_rules(text, target_tokens)
    else:
        raise ValueError(f"Unknown mode: {mode}")

    compressed_chars = len(compressed)
    compressed_tokens_est = estimate_tokens(compressed)

    return CompressionResult(
        original_chars=original_chars,
        original_tokens_est=original_tokens_est,
        compressed_chars=compressed_chars,
        compressed_tokens_est=compressed_tokens_est,
        text=compressed,
    )


def _split_into_paragraphs(text: str) -> list[str]:
    paragraphs = re.split(r"\n\s*\n", text)
    return [p.strip() for p in paragraphs if p.strip()]


def _first_sentence(paragraph: str) -> str:
    parts = re.split(r"(?<=[.!?])\s+", paragraph.strip())
    return parts[0].strip() if parts else paragraph.strip()


def _compress_summarize(text: str, target_tokens: int | None) -> str:
    paragraphs = _split_into_paragraphs(text)
    summarized_chunks: list[str] = []

    for p in paragraphs:
        # Short or heading-ish? keep full
        if len(p) <= 120:
            summarized_chunks.append(p)
        else:
            summarized_chunks.append(_first_sentence(p))

    candidate = "\n\n".join(summarized_chunks)

    if target_tokens is not None:
        est = estimate_tokens(candidate)
        if est > target_tokens:
            while summarized_chunks and est > target_tokens:
                summarized_chunks.pop()
                candidate = "\n\n".join(summarized_chunks)
                est = estimate_tokens(candidate)

    return candidate


def _compress_rules(text: str, target_tokens: int | None) -> str:
    text = re.sub(r"\r", "\n", text)
    lines = text.splitlines()

    rule_like: list[str] = []
    rule_keywords = [
        "should",
        "must",
        "must not",
        "do not",
        "don’t",
        "avoid",
        "recommended",
        "is required to",
    ]

    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue

        lower = stripped.lower()

        # Simple heading-like lines
        if stripped.endswith(":") or stripped.istitle():
            rule_like.append(stripped)
            continue

        # Lines starting with verbs that sound like rules
        if re.match(r"^(do|don't|use|avoid|ensure|make sure|always|never)\b", lower):
            rule_like.append(stripped)
            continue

        # Lines containing strong rule keywords
        if any(k in lower for k in rule_keywords):
            rule_like.append(stripped)
            continue

    compressed = "\n".join(rule_like)

    if target_tokens is not None:
        est = estimate_tokens(compressed)
        if est > target_tokens:
            rule_lines = compressed.splitlines()
            while rule_lines and est > target_tokens:
                rule_lines.pop()
                compressed = "\n".join(rule_lines)
                est = estimate_tokens(compressed)

    return compressed
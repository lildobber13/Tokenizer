from __future__ import annotations

import argparse
from pathlib import Path

from .io_utils import load_text
from .core import compress_text, CompressionMode


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Compress large documents into token-efficient versions for LLM reference."
    )
    parser.add_argument(
        "--input",
        "-i",
        required=True,
        help="Path to input file (.pdf, .txt, .md)",
    )
    parser.add_argument(
        "--output",
        "-o",
        required=True,
        help="Path to output text file.",
    )
    parser.add_argument(
        "--mode",
        "-m",
        choices=["summarize", "rules"],
        default="summarize",
        help="Compression mode to use.",
    )
    parser.add_argument(
        "--target-tokens",
        "-t",
        type=int,
        default=None,
        help="Approximate max tokens for compressed output.",
    )

    args = parser.parse_args()

    input_path = Path(args.input)
    output_path = Path(args.output)
    mode: CompressionMode = args.mode  # type: ignore

    print(f"Loading: {input_path}")
    text = load_text(input_path)

    print(f"Compressing in '{mode}' mode...")
    result = compress_text(text, mode=mode, target_tokens=args.target_tokens)

    print(
        f"Original: {result.original_chars} chars (~{result.original_tokens_est} tokens)"
    )
    print(
        f"Compressed: {result.compressed_chars} chars (~{result.compressed_tokens_est} tokens)"
    )

    output_path.write_text(result.text, encoding="utf-8")
    print(f"Saved compressed text to: {output_path}")


if __name__ == "__main__":
    main()
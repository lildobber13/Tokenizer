from pathlib import Path
from PyPDF2 import PdfReader
from typing import Union


def load_text(path: Union[str, Path]) -> str:
    path = Path(path)
    suffix = path.suffix.lower()

    if suffix in {".txt", ".md"}:
        return path.read_text(encoding="utf-8", errors="ignore")

    if suffix == ".pdf":
        return _load_pdf_text(path)

    raise ValueError(f"Unsupported file type: {suffix}")


def _load_pdf_text(path: Path) -> str:
    reader = PdfReader(str(path))
    chunks = []
    for page in reader.pages:
        try:
            text = page.extract_text() or ""
        except Exception:
            text = ""
        chunks.append(text)
    raw = "\n".join(chunks)
    return _clean_raw_pdf_text(raw)


def _clean_raw_pdf_text(text: str) -> str:
    """Basic cleanup for PDF-derived text."""
    import re

    text = re.sub(r"\r", "\n", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{2,}", "\n\n", text)

    # Remove pure page-number lines
    lines = text.splitlines()
    cleaned_lines = []
    for line in lines:
        stripped = line.strip()
        if stripped.isdigit() and len(stripped) <= 3:
            continue
        cleaned_lines.append(line)
    return "\n".join(cleaned_lines)
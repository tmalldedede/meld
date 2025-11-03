#!/usr/bin/env python3
"""
Batch convert PDF files inside the paper directory into plain-text files.

Usage:
    python scripts/convert_paper_pdfs.py [target_directory]

When no directory is provided, the script looks for a folder named 'paper'
in the current working directory.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Iterable, List, Tuple

try:
    from PyPDF2 import PdfReader
except ImportError as exc:  # pragma: no cover - helpful error message
    sys.stderr.write(
        "PyPDF2 is required for PDF extraction.\n"
        "Install it with 'pip install PyPDF2' and rerun the script.\n"
    )
    raise SystemExit(1) from exc


def find_pdf_files(root: Path) -> List[Path]:
    """Return all PDF files under root, including ones without .pdf suffix."""
    def is_pdf(path: Path) -> bool:
        if not path.is_file():
            return False
        if path.suffix.lower() == ".pdf":
            return True
        try:
            with path.open("rb") as handle:
                signature = handle.read(5)
            return signature.startswith(b"%PDF")
        except OSError:
            return False

    return sorted(path for path in root.rglob("*") if is_pdf(path))


def pdf_to_text(pdf_path: Path) -> Tuple[bool, str]:
    """
    Convert a single PDF to text.

    Returns:
        (success flag, output path or error message)
    """
    try:
        reader = PdfReader(str(pdf_path))
        extracted_text: List[str] = []
        for idx, page in enumerate(reader.pages):
            try:
                text = page.extract_text() or ""
            except Exception as page_err:  # pragma: no cover - defensive
                return False, f"{pdf_path.name}: failed to extract page {idx + 1}: {page_err}"
            extracted_text.append(text.rstrip())
        content = "\n\n".join(extracted_text).strip() + "\n"
    except Exception as exc:
        return False, f"{pdf_path.name}: failed to read PDF ({exc})"

    target_path = pdf_path.with_suffix(".txt")
    try:
        target_path.write_text(content, encoding="utf-8")
    except Exception as exc:  # pragma: no cover - filesystem errors
        return False, f"{pdf_path.name}: failed to write output ({exc})"
    return True, str(target_path)


def main(argv: List[str]) -> int:
    target_dir = Path(argv[1]).expanduser().resolve() if len(argv) > 1 else (Path.cwd() / "paper").resolve()
    if not target_dir.exists() or not target_dir.is_dir():
        sys.stderr.write(f"Target directory not found: {target_dir}\n")
        return 1

    pdf_files = find_pdf_files(target_dir)
    if not pdf_files:
        print(f"No PDF files found in {target_dir}")
        return 0

    print(f"Found {len(pdf_files)} PDF file(s) under {target_dir}")
    converted = []
    failures = []

    for pdf_path in pdf_files:
        ok, info = pdf_to_text(pdf_path)
        if ok:
            converted.append((pdf_path, Path(info)))
            print(f"[OK] {pdf_path} -> {info}")
        else:
            failures.append((pdf_path, info))
            print(f"[FAIL] {pdf_path}: {info}")

    print("\nConversion summary:")
    print(f"  Successful: {len(converted)}")
    print(f"  Failed: {len(failures)}")

    if failures:
        print("  Failed files:")
        for _, message in failures:
            print(f"    - {message}")

    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

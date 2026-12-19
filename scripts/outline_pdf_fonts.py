#!/usr/bin/env python3
"""Convert text in vector PDFs to outline paths to avoid repeated font subsets."""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import tempfile
from pathlib import Path


def outline_pdf(pdf_path: Path) -> None:
    required = ("pdftocairo", "rsvg-convert")
    missing = [command for command in required if shutil.which(command) is None]
    if missing:
        raise SystemExit(f"missing required commands: {', '.join(missing)}")

    with tempfile.TemporaryDirectory(prefix="outline-pdf-") as temporary:
        temporary_path = Path(temporary)
        svg_path = temporary_path / f"{pdf_path.stem}.svg"
        output_path = temporary_path / pdf_path.name
        subprocess.run(
            ["pdftocairo", "-svg", str(pdf_path), str(svg_path)],
            check=True,
        )
        subprocess.run(
            [
                "rsvg-convert",
                "-f",
                "pdf",
                "-d",
                "72",
                "-p",
                "72",
                "-o",
                str(output_path),
                str(svg_path),
            ],
            check=True,
        )
        os.replace(output_path, pdf_path)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("pdf", type=Path, nargs="+")
    args = parser.parse_args()
    for pdf_path in args.pdf:
        outline_pdf(pdf_path)
        print(f"outlined {pdf_path}")


if __name__ == "__main__":
    main()

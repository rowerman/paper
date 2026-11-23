#!/usr/bin/env python3
"""Extract Introduction / Related Work sections from indexed reference PDFs.

Input : reference-papers/paper-index.csv
        reference-papers/<descriptive-name>.pdf
Output: analysis/data/paper-sections/<N>-<slug>.txt
        analysis/data/paper-sections/index.md

Run: python3 scripts/extract_paper_sections.py
"""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
PDF_DIR = ROOT / "reference-papers"
INDEX_FILE = PDF_DIR / "paper-index.csv"
OUT_DIR = ROOT / "analysis" / "data" / "paper-sections"

# "/t_ting" -> "tting", "/f_ield" -> "field": damaged ligature characters in some PDFs.
LIGATURE_FIX = re.compile(r"/([A-Za-z])_")

NUMBERED_HEADING = re.compile(
    r"^(?:(?P<roman>[IVX]{1,5})|(?P<arabic>\d{1,2}))[.)]?\s+(?P<title>[A-Z][^.]{2,70})$"
)
PLAIN_HEADING = re.compile(
    r"^(?P<title>(?:Related|Prior|Previous|Background|Introduction|Motivation|Preliminary)"
    r"[A-Za-z \-&/]*(?:Work|Background|Studies|Literature|Motivation)?)$"
)
ROMAN = {"I": 1, "V": 5, "X": 10}

INTRO_WORDS = ("introduction",)
MOTIVATION_WORDS = ("motivation",)
RELATED_WORDS = ("related work", "related studies", "prior work", "previous work", "literature review")
BACKGROUND_WORDS = ("background", "preliminar", "motivation and background")


def normalize(text: str) -> str:
    text = LIGATURE_FIX.sub(r"\1", text)
    text = text.replace("\u00ad", "")
    # Some PDFs map glyphs to lone surrogates; drop them so the dump stays valid UTF-8.
    return text.encode("utf-8", "ignore").decode("utf-8", "ignore")


def page_texts(pdf: Path) -> list[str]:
    return [normalize(page.extract_text() or "") for page in PdfReader(str(pdf)).pages]


def key(title: str) -> str:
    return re.sub(r"\s+", "", title).lower()


def roman_value(number: str) -> int:
    total = 0
    for char in reversed(number):
        total += ROMAN[char]
    return total


def heading_value(number: str) -> int | None:
    if not number:
        return None
    return int(number) if number.isdigit() else roman_value(number)


def raw_candidates(pages: list[str]) -> list[tuple[int, int, str, str]]:
    """Return (page_no, line_no, number, title) for every heading-like line."""
    found = []
    for page_no, text in enumerate(pages, start=1):
        for line_no, raw in enumerate(text.splitlines()):
            line = raw.strip()
            if not line or len(line) > 80 or ":" in line or line.endswith("-"):
                continue
            match = NUMBERED_HEADING.match(line)
            if match:
                number = match.group("roman") or match.group("arabic")
                title = re.sub(r"\s*\d{1,3}$", "", match.group("title").strip())
                if 3 <= len(title) <= 60 and len(title.split()) <= 9:
                    found.append((page_no, line_no, number, title))
                continue
            plain = PLAIN_HEADING.match(line)
            if plain and 3 <= len(plain.group("title").strip()) <= 60:
                found.append((page_no, line_no, "", plain.group("title").strip()))
    return found


def page_slice(pages: list[str], start: tuple[int, int], end: tuple[int, int] | None) -> str:
    start_page, start_line = start
    end_page = end[0] if end else len(pages)
    end_line = end[1] if end else None
    chunks = []
    for page_no in range(start_page, end_page + 1):
        lines = pages[page_no - 1].splitlines()
        first = start_line + 1 if page_no == start_page else 0
        last = end_line if (page_no == end_page and end_line is not None) else len(lines)
        chunks.append(f"[page {page_no}]")
        chunks.extend(lines[first:last])
    return "\n".join(chunks).strip()


def outline(pages: list[str]) -> list[tuple[int, int, int, str, str]]:
    """Return (section_idx, page_no, line_no, number, title) for accepted headings.

    A heading is accepted when it owns a substantial text body, appears in
    monotonic numbering order, and is not a table-of-contents or list artifact.
    """
    candidates = raw_candidates(pages)
    # Deduplicate repeated titles (TOC + body) keeping the occurrence with the longest body.
    best: dict[str, tuple[int, int, str, str]] = {}
    for idx, (page_no, line_no, number, title) in enumerate(candidates):
        end = candidates[idx + 1][:2] if idx + 1 < len(candidates) else None
        body = page_slice(pages, (page_no, line_no), end)
        current = best.get(key(title))
        if current is None or len(body) > current[4]:
            best[key(title)] = (page_no, line_no, number, title, len(body))

    accepted = []
    last = {"arabic": 0, "roman": 0}
    for page_no, line_no, number, title, body_len in sorted(best.values(), key=lambda item: item[:2]):
        value = heading_value(number)
        style = "roman" if number and not number.isdigit() else "arabic"
        # Section numbering is consecutive; enumerate-style items ("1. Perform port
        # scanning") restart at 1 inside a section and are rejected here.
        consecutive = value is not None and value in (last[style] + 1, last[style] + 2)
        if body_len < 400 or (value is not None and not consecutive):
            continue
        if value is not None:
            last[style] = value
        accepted.append((len(accepted), page_no, line_no, number, title))
    return accepted


def pick(headings, words):
    for idx, (_, _, _, _, title) in enumerate(headings):
        flat = key(title)
        if any(word.replace(" ", "") in flat for word in words):
            return idx
    return None


def indexed_papers() -> list[tuple[int, Path]]:
    with INDEX_FILE.open(encoding="utf-8", newline="") as handle:
        rows = [row for row in csv.DictReader(handle) if row["download_status"] == "downloaded"]
    papers = [(int(row["paper_id"]), PDF_DIR / row["filename"]) for row in rows]
    missing = [path for _, path in papers if not path.is_file()]
    if missing:
        raise FileNotFoundError("indexed PDFs missing: " + ", ".join(map(str, missing)))
    return sorted(papers)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    index_rows = []
    for paper_id, pdf in indexed_papers():
        pages = page_texts(pdf)
        headings = outline(pages)
        first_page = pages[0].splitlines() if pages else []
        title = next((line.strip() for line in first_page[:8] if len(line.strip()) > 25), "")

        intro_idx = pick(headings, INTRO_WORDS)
        if intro_idx is None and headings and MOTIVATION_WORDS[0].replace(" ", "") in key(headings[0][4]):
            intro_idx = 0
        related_idx = pick(headings, RELATED_WORDS)
        fallback = False
        if related_idx is None:
            related_idx = pick(headings, BACKGROUND_WORDS)
            fallback = related_idx is not None

        parts = [f"# Paper {paper_id}", f"file: {pdf.name}", f"detected_title: {title}", ""]
        parts.append("## Headings")
        parts.extend(
            f"- {('' if not num else num + '. ')}{name} (p.{page}, line {line})"
            for _, page, line, num, name in headings
        )
        captured = []
        intro_start = headings[intro_idx][1:3] if intro_idx is not None else None
        if intro_idx is not None and intro_idx + 1 < len(headings):
            intro_end = headings[intro_idx + 1][1:3]
        elif headings:
            intro_end = headings[0][1:3]
        else:
            intro_end = None
        if intro_start is None:
            intro_start = (1, 0)
            captured.append("Introduction [fallback: page 1 to next heading]")
        else:
            captured.append("Introduction")
        # Guard against a stale boundary and cap the intro at five pages.
        if intro_end is not None and intro_end <= intro_start:
            intro_end = None
        if intro_end is None or intro_end[0] - intro_start[0] > 5:
            intro_end = (min(intro_start[0] + 5, len(pages)), 0)
        parts += ["", f"## {captured[-1]} (raw)", "", page_slice(pages, intro_start, intro_end)]

        if related_idx is not None:
            label = "Related Work" + (" [fallback: Background/Preliminary]" if fallback else "")
            captured.append(label)
            end = headings[related_idx + 1][1:3] if related_idx + 1 < len(headings) else None
            parts += ["", f"## {label} (raw)", "", page_slice(pages, headings[related_idx][1:3], end)]
        (OUT_DIR / f"{paper_id}-sections.txt").write_text("\n".join(parts), encoding="utf-8")

        index_rows.append(
            {
                "id": paper_id,
                "pages": len(pages),
                "title": title[:120],
                "headings": len(headings),
                "intro": "yes" if intro_idx is not None else "MISSING",
                "related": "background-fallback" if fallback else ("yes" if related_idx is not None else "MISSING"),
                "outline": " | ".join(f"{num}.{name}" if num else name for _, _, _, num, name in headings),
            }
        )

    index_md = ["# Section extraction index", "", "| id | pages | intro | related | title |", "|---|---|---|---|---|"]
    index_md += [f"| {r['id']} | {r['pages']} | {r['intro']} | {r['related']} | {r['title'][:80]} |" for r in index_rows]
    index_md += ["", "## Detected outlines", ""]
    index_md += [f"- **{r['id']}** {r['outline']}" for r in index_rows]
    (OUT_DIR / "index.md").write_text("\n".join(index_md), encoding="utf-8")
    (OUT_DIR / "index.json").write_text(json.dumps(index_rows, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {len(index_rows)} section files to {OUT_DIR}")


if __name__ == "__main__":
    main()

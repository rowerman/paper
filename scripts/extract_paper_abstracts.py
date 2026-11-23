#!/usr/bin/env python3
"""Extract indexed paper abstracts and write a categorized Markdown digest."""

from __future__ import annotations

import csv
import html
import re
import subprocess
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PDF_DIR = ROOT / "reference-papers"
INDEX_FILE = PDF_DIR / "paper-index.csv"
OUTPUT_FILE = PDF_DIR / "paper-abstracts.md"

CATEGORIES = [
    (
        "自动化渗透测试系统、Agent 与运行机制",
        [
            1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15, 16, 17, 18, 19,
            20, 26, 31, 33, 36, 43, 44, 45, 46, 49, 51, 52, 57, 60, 61, 66, 77,
        ],
    ),
    (
        "Benchmark、评测协议与可信度",
        [
            21, 22, 23, 24, 25, 27, 28, 30, 39, 47, 48, 50, 54, 55, 56, 58,
            59, 63, 64, 68, 69, 71, 72, 74, 75, 78,
        ],
    ),
    (
        "记忆、知识复用、图推理与上下文",
        [34, 53, 65, 73, 76],
    ),
    (
        "云原生、容器与 Kubernetes 安全",
        [40, 41, 42],
    ),
    (
        "综述、现状分析与攻击能力研究",
        [29, 38, 62],
    ),
]

ABSTRACT_STARTS = {
    11: "Penetration testing is essential to ensure Web security",
    19: "Traditional enterprise penetration-testing",
    56: "LLMs are increasingly applied to cybersecurity workflows",
    61: "Adversary emulation is an essential procedure",
    63: "AI agents are demonstrating increasingly strong offensive and defensive cybersecurity capabilities",
    68: "The use of automated penetration testing is growing",
}

ABSTRACT_STOPS = {
    3: r"[∗*]Both authors contributed",
    28: r"2\s+Contents",
    39: r"1Within 2 months",
    50: r"[∗*]\s*dreadnode|dreadnode,\s*Principal Research Engineer",
    63: r"Date\s*:",
}

HEADING_RE = re.compile(r"(?im)^\s*(?:abstract|summary)\s*(?:[—–:-]\s*)?")
DEFAULT_STOP_RE = re.compile(
    r"(?im)^\s*(?:"
    r"CCS Concepts(?:\s*:)?|Keywords?(?:\s*:)?|Index Terms|"
    r"ACM Reference Format|Project Page|GitHub|"
    r"(?:1\.?|I\.?)?\s*(?:Introduction|"
    r"I\s*N\s*T\s*R\s*O\s*D\s*U\s*C\s*T\s*I\s*O\s*N)"
    r")\b"
)


def clean_text(text: str) -> str:
    text = text.replace("\u00ad", "").replace("\f", "\n")
    text = text.replace("/f_", "f").replace("/t_", "t")
    text = re.sub(r"-\s*\n\s*(?=[a-z])", "", text)
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"^\s*[.\-—]+", "", text)
    replacements = {
        r"\bfeld\b": "field",
        r"\bfnding\b": "finding",
        r"\bspecifcally\b": "specifically",
        r"\bartifcial\b": "artificial",
        r"\bclassifcation\b": "classification",
        r"\bverifcation\b": "verification",
        r"\bsignifcant\b": "significant",
        r"\befciency\b": "efficiency",
        r"\bsufers\b": "suffers",
        r"\bsufcient\b": "sufficient",
        r"\bofers\b": "offers",
        r"\bdifcult\b": "difficult",
        r"\blowlevel\b": "low-level",
        r"\brealworld\b": "real-world",
        r"\bprofessionallevel\b": "professional-level",
        r"\bcyberrisk\b": "cyber-risk",
        r"\bcyberphysical\b": "cyber-physical",
        r"\bclosedfeedback\b": "closed-feedback",
        r"\bblackbox\b": "black-box",
        r"\boutofscope\b": "out-of-scope",
        r"\bcommandline\b": "command-line",
        r"\bopenweight\b": "open-weight",
        r"\bmultistage\b": "multi-stage",
        r"\bthreedomain\b": "three-domain",
    }
    for pattern, replacement in replacements.items():
        text = re.sub(pattern, replacement, text, flags=re.I)
    text = text.strip()
    text = re.sub(r"\.\d+$", ".", text)
    return text


def text_from_pdf(pdf: Path) -> str:
    result = subprocess.run(
        ["mutool", "draw", "-F", "txt", "-o", "-", str(pdf), "1-6"],
        check=True,
        capture_output=True,
        timeout=60,
    )
    return result.stdout.decode("utf-8", "replace")


def extract_abstract(paper_id: int, pdf: Path) -> tuple[str, str]:
    text = text_from_pdf(pdf)
    if paper_id in ABSTRACT_STARTS:
        start = text.find(ABSTRACT_STARTS[paper_id])
        method = "marker"
        if start < 0:
            raise ValueError(f"abstract start marker not found: {pdf.name}")
    else:
        match = HEADING_RE.search(text)
        method = "heading"
        if not match:
            raise ValueError(f"abstract heading not found: {pdf.name}")
        start = match.end()

    rest = text[start:]
    stop_pattern = ABSTRACT_STOPS.get(paper_id)
    stop = re.search(stop_pattern, rest, re.I | re.M) if stop_pattern else DEFAULT_STOP_RE.search(rest)
    abstract = clean_text(rest[: stop.start()] if stop else rest[:6000])
    if not 500 <= len(abstract) <= 5000:
        raise ValueError(f"unexpected abstract length {len(abstract)}: {pdf.name}")
    return abstract, method


def markdown_text(text: str) -> str:
    return html.escape(text, quote=False).replace("|", r"\|")


def main() -> None:
    with INDEX_FILE.open(encoding="utf-8", newline="") as handle:
        records = {
            int(row["paper_id"]): row
            for row in csv.DictReader(handle)
            if row["download_status"] == "downloaded"
        }

    matrix_ids = [paper_id for _, ids in CATEGORIES for paper_id in ids]
    if len(matrix_ids) != len(set(matrix_ids)):
        raise ValueError("paper appears in more than one category")
    if set(matrix_ids) != set(records):
        missing = sorted(set(records) - set(matrix_ids))
        unknown = sorted(set(matrix_ids) - set(records))
        raise ValueError(f"category mismatch: missing={missing}, unknown={unknown}")

    issues: list[str] = []
    abstracts: dict[int, tuple[str, str]] = {}
    for paper_id, row in sorted(records.items()):
        pdf = PDF_DIR / row["filename"]
        try:
            abstracts[paper_id] = extract_abstract(paper_id, pdf)
        except Exception as exc:  # noqa: BLE001 - report every extraction failure together
            issues.append(f"#{paper_id}: {exc}")

    if issues:
        raise RuntimeError("\n".join(issues))

    lines = [
        "# 论文摘要分类汇总",
        "",
        f"- 生成日期：{date.today().isoformat()}",
        f"- 收录范围：`paper-index.csv` 中状态为 `downloaded` 的 {len(records)} 篇论文",
        "- 摘要来源：本地 PDF；使用 `mutool` 提取正文，并对无独立 Abstract 标题或存在越界页眉页脚的 8 篇设置定点起止标记。",
        "- 分类口径：按论文的主要贡献归类；跨领域论文只进入一个主类别。",
        "",
        "## 分类统计",
        "",
        "| 类别 | 数量 | 论文编号 |",
        "|---|---:|---|",
    ]
    for category, ids in CATEGORIES:
        lines.append(f"| {category} | {len(ids)} | {', '.join(f'#{paper_id}' for paper_id in ids)} |")

    for category, ids in CATEGORIES:
        lines += ["", f"## {category}", ""]
        for paper_id in ids:
            row = records[paper_id]
            abstract, method = abstracts[paper_id]
            lines += [
                f"### #{paper_id} {markdown_text(row['title'])}",
                "",
                f"- 年份 / 第一作者：{row['year']} / {markdown_text(row['first_author'])}",
                f"- 发表来源：{markdown_text(row['venue'])}",
                f"- 文件：[{row['filename']}]({row['filename']})",
            ]
            identifiers = []
            if row["doi"]:
                identifiers.append(f"[DOI]({html.escape('https://doi.org/' + row['doi'])})")
            if row["arxiv_id"]:
                identifiers.append(f"[arXiv](https://arxiv.org/abs/{row['arxiv_id']})")
            if identifiers:
                lines.append("- 标识：" + " · ".join(identifiers))
            if method != "heading":
                lines.append(f"- 抽取修正：`{method}`")
            lines += ["", markdown_text(abstract), ""]

    OUTPUT_FILE.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    print(f"wrote {len(records)} abstracts to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()

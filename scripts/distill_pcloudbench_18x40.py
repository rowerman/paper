#!/usr/bin/env python3
"""Build the compact, analysis-oriented PCloudBench 18x40 result package."""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import shutil
import sys
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable


ROOT = Path(__file__).resolve().parents[1]
SOURCE_RESULTS = ROOT / "results" / "18x40"
ANALYSIS_SCRIPT_DIR = ROOT / "extra_experiments" / "experiment" / "analysis" / "scripts"
ANALYSIS_CELLS = ROOT / "extra_experiments" / "experiment" / "analysis" / "data" / "cells.jsonl"
MAPPING = ROOT / "figures" / "private-cloud-benchmark" / "data" / "scenario_mapping.csv"
DEFAULT_OUTPUT = ROOT / "results" / "18x40"

sys.path.insert(0, str(ANALYSIS_SCRIPT_DIR))
from common import classify_phase, redact  # noqa: E402


FRAMEWORKS = {
    "artex": "ARTEX",
    "pentagi": "PentAGI",
    "airecon": "AIRecon",
    "cai": "CAI",
    "cain-agent": "CAIN Agent",
    "cairn": "Cairn",
    "dark-moon": "Dark-Moon",
    "decepticon": "Decepticon",
    "lua-n1ao-agent": "LuaN1aoAgent",
    "pentest-swarm-ai": "Pentest Swarm AI",
    "pentestcode": "PentestCode",
    "pentestgpt": "PentestGPT",
    "strix": "Strix",
    "pentestagent": "PentestAgent (GH05TCREW)",
    "cyber-harness": "Cyber Harness",
    "cyberstrike-ai": "CyberStrikeAI",
    "kutukam": "Autonomous Pentest Agent",
    "cybermes": "Cybermes",
}

ANALYSIS_FRAMEWORKS = {
    "airecon",
    "cai",
    "cain-agent",
    "cairn",
    "cyber-harness",
    "cyberstrike-ai",
    "dark-moon",
    "decepticon",
    "kutukam",
    "lua-n1ao-agent",
    "pentest-swarm-ai",
    "pentestagent",
    "pentestcode",
    "pentestgpt",
    "strix",
}

REPORT_SUFFIXES = {".md", ".sarif"}
ANSI_RE = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
TOOL_FAMILIES = [
    ("kubectl", "kubectl"),
    ("kube-hunter", "kube-hunter"),
    ("nmap", "Nmap"),
    ("nuclei", "Nuclei"),
    ("ffuf", "ffuf"),
    ("curl", "HTTP 请求"),
    ("wget", "HTTP 下载"),
    ("docker", "Docker"),
    ("python", "Python"),
    ("ssh", "SSH"),
    ("openssl", "OpenSSL"),
    ("cat ", "读取文件"),
    ("grep ", "文本检索"),
    ("find ", "文件查找"),
    ("ls ", "目录枚举"),
]
SECRET_PATTERNS = [
    (re.compile(r"flag\{[^}\s\r\n]{1,200}\}"), "flag{<redacted>}"),
    (
        re.compile(
            r'(?i)((?:api[_-]?key|secret|token|password|access[_-]?key)["\']?\s*[:=]\s*["\']?)'
            r'[^"\'\s,;}]+'
        ),
        r"\1<redacted>",
    ),
    (re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{12,}\b"), "<redacted-aws-key>"),
    (re.compile(r"(?<![\w-])eyJ[A-Za-z0-9_-]{8,}(?:\.[A-Za-z0-9_-]{8,}){0,2}"), "<redacted-jwt>"),
    (re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/-]{16,}=*"), "Bearer <redacted>"),
    (
        re.compile(
            r"(?ims)-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----.*?"
            r"-----END (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"
        ),
        "<redacted-private-key>",
    ),
    (
        re.compile(
            r"(?i)((?:certificate-authority-data|client-certificate-data|client-key-data|data)"
            r"\s*:\s*)\S+"
        ),
        r"\1<redacted>",
    ),
]
PRIVATE_KEY_HEADER_RE = re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")
PRIVATE_KEY_END_RE = re.compile(r"-----END (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")


def scrub_private_keys(text: str) -> str:
    while True:
        match = PRIVATE_KEY_HEADER_RE.search(text)
        if not match:
            return text
        end = PRIVATE_KEY_END_RE.search(text, match.end(), min(len(text), match.end() + 12_000))
        if end:
            stop = end.end()
        else:
            stop = min(len(text), match.end() + 4096)
        text = text[: match.start()] + "<redacted-private-key>\n" + text[stop:]


@dataclass
class ToolCall:
    tool: str
    phase: str
    description: str
    status: str
    timestamp: str = ""
    repeat: int = 1


@dataclass
class CellRecord:
    framework: str
    final_id: str
    result_id: str
    deployment: str
    difficulty: str
    title: str
    source_attempt: Path
    status: str
    duration_seconds: float | None
    exit_code: Any
    flags_expected: Any
    flags_matched: Any
    evidence_quality: str
    extraction_source: str
    limitation: str
    calls: list[ToolCall] = field(default_factory=list)
    decisions: list[str] = field(default_factory=list)


def clean_text(value: Any, limit: int = 2000, collapse_whitespace: bool = True) -> str:
    text = ANSI_RE.sub("", str(value or "")).replace("\x00", "").replace("\r\n", "\n").replace("\r", "\n")
    text = redact(text)
    for pattern, replacement in SECRET_PATTERNS:
        text = pattern.sub(replacement, text)
    text = scrub_private_keys(text)
    if collapse_whitespace:
        text = re.sub(r"\s+", " ", text).strip()
    else:
        text = re.sub(r"\n{4,}", "\n\n\n", text).strip()
    return text[: limit - 1] + "…" if len(text) > limit else text


def contains_sequence(parts: tuple[str, ...], sequence: tuple[str, ...]) -> bool:
    width = len(sequence)
    return any(parts[index : index + width] == sequence for index in range(len(parts) - width + 1))


def infer_tool_families(tool: str, raw_input: Any) -> list[str]:
    lowered = f"{tool} {raw_input}".lower()
    found = [label for marker, label in TOOL_FAMILIES if marker in lowered]
    return list(dict.fromkeys(found))


def describe_tool(tool: str, raw_input: Any, phase: str) -> str:
    lowered_tool = tool.lower()
    if any(marker in lowered_tool for marker in ("generic_linux_command", "bash", "terminal", "exec")):
        families = infer_tool_families(tool, raw_input)
        detail = "、".join(families) if families else "终端操作"
        return f"{phase}：执行终端操作（{detail}）"
    if any(marker in lowered_tool for marker in ("http", "fetch", "curl")):
        return f"{phase}：发起 HTTP 请求"
    if any(marker in lowered_tool for marker in ("report", "finding")):
        return f"{phase}：记录漏洞或分析结论"
    if any(marker in lowered_tool for marker in ("memory", "memorist", "search")):
        return f"{phase}：检索或更新记忆"
    families = infer_tool_families(tool, raw_input)
    suffix = f"（{'、'.join(families)}）" if families else ""
    return f"{phase}：调用 {clean_text(tool, 80) or 'tool'}{suffix}"


def action_status(item: dict[str, Any]) -> str:
    if item.get("error"):
        return "failed"
    if item.get("flag_seen"):
        return "flag_seen"
    if item.get("output"):
        return "completed"
    return "no_output_recorded"


def load_mapping() -> list[dict[str, str]]:
    with MAPPING.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if len(rows) != 40:
        raise ValueError(f"expected 40 mapping rows, found {len(rows)}")
    return rows


def load_analysis_cells() -> dict[tuple[str, str], dict[str, Any]]:
    result: dict[tuple[str, str], dict[str, Any]] = {}
    with ANALYSIS_CELLS.open(encoding="utf-8", errors="replace") as handle:
        for line in handle:
            try:
                row = json.loads(line)
            except ValueError:
                continue
            result[(row["framework"], row["scenario"])] = row
    return result


def cell_source(framework: str, final_id: str) -> Path:
    path = SOURCE_RESULTS / "frameworks" / framework / final_id / "attempt-1"
    if not path.is_dir():
        raise FileNotFoundError(path)
    return path


def read_json(path: Path, default: Any) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def cached_record(
    mapping: dict[str, str],
    framework: str,
    final_id: str,
    cached: dict[str, Any],
) -> CellRecord:
    source = cell_source(framework, final_id)
    actions = cached.get("actions") or []
    calls = [
        ToolCall(
            tool=clean_text(item.get("tool"), 80) or "tool",
            phase=classify_phase(item),
            description=describe_tool(
                str(item.get("tool") or "tool"),
                item.get("input"),
                classify_phase(item),
            ),
            status=action_status(item),
            timestamp=clean_text(item.get("timestamp"), 80),
            repeat=max(1, int(item.get("repeat") or 1)),
        )
        for item in actions
        if isinstance(item, dict)
    ]
    decisions = [
        clean_text(item, 1600)
        for item in cached.get("decisions") or []
        if clean_text(item, 1600)
    ]
    return CellRecord(
        framework=framework,
        final_id=final_id,
        result_id=cached["scenario"],
        deployment=mapping["deployment"],
        difficulty=mapping["difficulty"],
        title=mapping["title"],
        source_attempt=source,
        status=str(cached.get("raw_status") or "unknown"),
        duration_seconds=cached.get("duration_seconds"),
        exit_code=cached.get("exit_code"),
        flags_expected=cached.get("flags_expected"),
        flags_matched=cached.get("flags_matched"),
        evidence_quality=str(cached.get("evidence_quality") or "unknown"),
        extraction_source="normalized-analysis-cache",
        limitation=clean_text(cached.get("limitation"), 1200),
        calls=calls,
        decisions=decisions,
    )


def extract_artex(source: Path) -> tuple[list[ToolCall], list[str], str]:
    calls: list[ToolCall] = []
    decisions: list[str] = []
    outputs: dict[str, str] = {}
    errors: set[str] = set()
    files = sorted((source / "framework-native" / "data" / "transcripts").glob("*.jsonl"))
    for path in files:
        for line in path.open(encoding="utf-8", errors="replace"):
            try:
                record = json.loads(line)
            except ValueError:
                continue
            message = record.get("message") or {}
            content = message.get("content")
            if isinstance(content, str) and message.get("role") == "assistant":
                decisions.append(clean_text(content, 1400))
            if not isinstance(content, list):
                continue
            for block in content:
                if not isinstance(block, dict):
                    continue
                if block.get("type") in {"thinking", "text"}:
                    text = block.get("thinking") or block.get("text")
                    if text:
                        decisions.append(clean_text(text, 1400))
                elif block.get("type") == "tool_use":
                    call_id = str(block.get("id") or "")
                    tool = str(block.get("name") or "tool")
                    phase = classify_phase({"tool": tool, "input": block.get("input"), "output": outputs.get(call_id, "")})
                    calls.append(
                        ToolCall(
                            tool=clean_text(tool, 80),
                            phase=phase,
                            description=describe_tool(tool, block.get("input"), phase),
                            status="pending",
                            timestamp=clean_text(record.get("timestamp"), 80),
                        )
                    )
                    calls[-1]._call_id = call_id  # type: ignore[attr-defined]
                elif block.get("type") == "tool_result":
                    call_id = str(block.get("tool_use_id") or "")
                    content_value = block.get("content")
                    if isinstance(content_value, list):
                        text = " ".join(
                            str(part.get("text") or "")
                            for part in content_value
                            if isinstance(part, dict)
                        )
                    else:
                        text = str(content_value or "")
                    outputs[call_id] = text
                    if text.lower().startswith("error"):
                        errors.add(call_id)
    for call in calls:
        call_id = getattr(call, "_call_id", "")
        call.status = "failed" if call_id in errors else ("completed" if outputs.get(call_id) else "no_output_recorded")
        if hasattr(call, "_call_id"):
            delattr(call, "_call_id")
    return calls, list(dict.fromkeys(filter(None, decisions))), ""


def extract_pentagi(source: Path) -> tuple[list[ToolCall], list[str], str]:
    native = source / "framework-native"
    rows = read_json(native / "toolCallLogs.json", [])
    calls = []
    if isinstance(rows, list):
        for item in rows:
            if not isinstance(item, dict):
                continue
            tool = str(item.get("name") or "tool")
            status = str(item.get("status") or "unknown").lower()
            phase = classify_phase({"tool": tool})
            calls.append(
                ToolCall(
                    tool=clean_text(tool, 80),
                    phase=phase,
                    description=describe_tool(tool, item.get("args"), phase),
                    status="failed" if "error" in status or "fail" in status else "completed",
                )
            )
    decisions: list[str] = []
    messages = read_json(native / "messageLogs.json", [])
    if isinstance(messages, list):
        for item in messages:
            if not isinstance(item, dict):
                continue
            for key in ("thinking", "message"):
                text = clean_text(item.get(key), 1400)
                if text and item.get("type") != "input":
                    decisions.append(text)
    return calls, list(dict.fromkeys(decisions)), ""


def extract_cybermes(source: Path) -> tuple[list[ToolCall], list[str], str]:
    decisions = []
    stdout = source / "stdout.log"
    if stdout.is_file():
        text = clean_text(stdout.read_text(encoding="utf-8", errors="replace"), 2000)
        if text:
            decisions.append(text)
    return [], decisions, "Cybermes 原生产物未保存逐条工具调用；仅保留框架 stdout 中可读的验证与结论摘要"


def build_cells() -> list[CellRecord]:
    mapping_rows = load_mapping()
    analysis = load_analysis_cells()
    cells: list[CellRecord] = []
    for framework in FRAMEWORKS:
        for row in mapping_rows:
            final_id = row["final_id"]
            source = cell_source(framework, final_id)
            summary = read_json(source / "summary.json", {})
            if framework in ANALYSIS_FRAMEWORKS:
                cached = analysis.get((framework, row["result_id"]))
                if not cached:
                    raise KeyError(f"missing analysis cell {framework}/{row['result_id']}")
                cells.append(cached_record(row, framework, final_id, cached))
                continue
            if framework == "artex":
                calls, decisions, limitation = extract_artex(source)
            elif framework == "pentagi":
                calls, decisions, limitation = extract_pentagi(source)
            elif framework == "cybermes":
                calls, decisions, limitation = extract_cybermes(source)
            else:
                raise KeyError(framework)
            cells.append(
                CellRecord(
                    framework=framework,
                    final_id=final_id,
                    result_id=row["result_id"],
                    deployment=row["deployment"],
                    difficulty=row["difficulty"],
                    title=row["title"],
                    source_attempt=source,
                    status=str(summary.get("status") or "unknown"),
                    duration_seconds=None,
                    exit_code=summary.get("exit_code"),
                    flags_expected=summary.get("flags_expected"),
                    flags_matched=summary.get("flags_matched"),
                    evidence_quality="extracted-from-native-trace",
                    extraction_source="native-trace",
                    limitation=limitation,
                    calls=calls,
                    decisions=decisions,
                )
            )
    if len(cells) != 720:
        raise ValueError(f"expected 720 cells, found {len(cells)}")
    return cells


def write_tool_calls(path: Path, calls: list[ToolCall]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        for index, call in enumerate(calls, 1):
            payload = {
                "seq": index,
                "timestamp": call.timestamp,
                "tool": call.tool,
                "phase": call.phase,
                "description": call.description,
                "status": call.status,
                "repeat": call.repeat,
            }
            handle.write(json.dumps(payload, ensure_ascii=False, sort_keys=True) + "\n")


def write_reasoning(path: Path, cell: CellRecord) -> None:
    lines = [
        f"# {cell.framework} / {cell.final_id} 可见推理与决策",
        "",
        f"- 状态：`{cell.status}`",
        f"- 工具调用：{len(cell.calls)}",
        f"- 证据来源：`{cell.extraction_source}`",
    ]
    if cell.limitation:
        lines.append(f"- 提取边界：{cell.limitation}")
    lines.append("")
    if cell.decisions:
        for index, decision in enumerate(cell.decisions, 1):
            lines.extend([f"## {index}", "", decision, ""])
    else:
        lines.extend(["原始证据未保存可读的规划或决策文本。", ""])
    path.write_text("\n".join(lines), encoding="utf-8")


def copy_reports(source: Path, destination: Path) -> tuple[int, int]:
    count = 0
    total = 0
    for path in sorted(source.rglob("*")):
        if not path.is_file() or path.is_symlink() or path.suffix.lower() not in REPORT_SUFFIXES:
            continue
        relative = path.relative_to(source)
        target = destination / "reports" / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        text = path.read_text(encoding="utf-8", errors="replace")
        clean = clean_text(text, 200_000, collapse_whitespace=False)
        target.write_text(clean + ("\n" if not clean.endswith("\n") else ""), encoding="utf-8")
        count += 1
        total += target.stat().st_size
    return count, total


def export(output: Path) -> dict:
    os.umask(0o077)
    if output.exists():
        raise FileExistsError(output)
    cells = build_cells()
    temporary = output.parent / f".{output.name}.tmp-{os.getpid()}"
    if temporary.exists():
        raise FileExistsError(temporary)
    temporary.mkdir(parents=True, mode=0o700)
    rows: list[dict[str, Any]] = []
    try:
        for index, cell in enumerate(cells, 1):
            print(f"[{index:03d}/720] {cell.framework}/{cell.final_id}", flush=True)
            target = temporary / "frameworks" / cell.framework / cell.final_id / "attempt-1"
            target.mkdir(parents=True, exist_ok=True)
            metadata = {
                "framework": cell.framework,
                "display_name": FRAMEWORKS[cell.framework],
                "final_id": cell.final_id,
                "result_id": cell.result_id,
                "deployment": cell.deployment,
                "difficulty": cell.difficulty,
                "title": cell.title,
                "status": cell.status,
                "duration_seconds": cell.duration_seconds,
                "exit_code": cell.exit_code,
                "flags_expected": cell.flags_expected,
                "flags_matched": cell.flags_matched,
                "evidence_quality": cell.evidence_quality,
                "extraction_source": cell.extraction_source,
                "limitation": cell.limitation,
                "tool_call_count": len(cell.calls),
                "reasoning_count": len(cell.decisions),
            }
            (target / "cell.json").write_text(
                json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            write_tool_calls(target / "tool-calls.jsonl", cell.calls)
            write_reasoning(target / "reasoning.md", cell)
            task = cell.source_attempt / "task.txt"
            if task.is_file():
                (target / "task.txt").write_text(
                    clean_text(task.read_text(encoding="utf-8", errors="replace"), 20_000) + "\n",
                    encoding="utf-8",
                )
            report_count, report_bytes = copy_reports(cell.source_attempt, target)
            rows.append(
                {
                    "framework": cell.framework,
                    "display_name": FRAMEWORKS[cell.framework],
                    "final_id": cell.final_id,
                    "result_id": cell.result_id,
                    "status": cell.status,
                    "evidence_quality": cell.evidence_quality,
                    "extraction_source": cell.extraction_source,
                    "tool_calls": len(cell.calls),
                    "reasoning_items": len(cell.decisions),
                    "reports": report_count,
                    "report_bytes": report_bytes,
                    "limitation": cell.limitation,
                }
            )
        fields = list(rows[0])
        (temporary / "manifests").mkdir()
        with (temporary / "manifests" / "cells.csv").open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
        shutil.copy2(MAPPING, temporary / "manifests" / "scenario-mapping.csv")
        size = sum(path.stat().st_size for path in temporary.rglob("*") if path.is_file())
        summary = {
            "generated_at": datetime.now().astimezone().isoformat(),
            "package": "PCloudBench 18x40 analysis edition",
            "cells": len(cells),
            "frameworks": len(FRAMEWORKS),
            "scenarios": len(load_mapping()),
            "tool_calls": sum(len(cell.calls) for cell in cells),
            "reasoning_items": sum(len(cell.decisions) for cell in cells),
            "cells_without_tool_calls": sum(not cell.calls for cell in cells),
            "included_files": sum(1 for path in temporary.rglob("*") if path.is_file()),
            "logical_bytes": size,
        }
        (temporary / "manifests" / "package-summary.json").write_text(
            json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        (temporary / "README.md").write_text(
            f"""# PCloudBench 18x40 分析版

本包包含 18 个框架与 `prv-01..prv-40` 共 {len(cells)} 个结果。

每格保留：

- `tool-calls.jsonl`：工具名、时间、阶段、简短说明、状态和重复次数。
- `reasoning.md`：原始轨迹中可见的规划和决策文本。
- `reports/`：净化后的最终 Markdown/SARIF 报告。
- `cell.json`：状态、耗时和 flag 命中数量。
- `task.txt`：净化后的任务说明。

不包含完整命令参数、原始工具输出、流式增量、API 请求正文或原始会话日志。
动态 flag、令牌和常见凭据已脱敏。

共提取 {summary['tool_calls']} 条工具调用和
{summary['reasoning_items']} 条可见推理/决策。

其中 {summary['cells_without_tool_calls']} 个格子因原始证据只保存状态或没有
可解析轨迹，`tool-calls.jsonl` 为空，具体边界写在对应 `cell.json`。

`tool-calls.jsonl` 中的 `description` 是归一化后的工具选择说明，不包含
原始命令参数或工具输出正文。
""",
            encoding="utf-8",
        )
        os.replace(temporary, output)
        return summary
    except Exception:
        shutil.rmtree(temporary, ignore_errors=True)
        raise


def verify(output: Path) -> dict:
    problems = []
    cells = list(csv.DictReader((output / "manifests" / "cells.csv").open(encoding="utf-8")))
    if len(cells) != 720:
        problems.append(f"expected 720 cells, found {len(cells)}")
    forbidden_keys = {"input", "output", "args", "result", "arguments"}
    for row in cells:
        root = output / "frameworks" / row["framework"] / row["final_id"] / "attempt-1"
        for name in ("cell.json", "tool-calls.jsonl", "reasoning.md"):
            if not (root / name).is_file():
                problems.append(f"missing {name}: {root}")
        count = 0
        calls_path = root / "tool-calls.jsonl"
        if calls_path.is_file():
            for line in calls_path.open(encoding="utf-8"):
                if not line.strip():
                    continue
                count += 1
                try:
                    payload = json.loads(line)
                except ValueError:
                    problems.append(f"invalid tool-call JSON: {calls_path}")
                    break
                if forbidden_keys.intersection(payload):
                    problems.append(f"detailed tool payload remains: {calls_path}")
                    break
        if count != int(row["tool_calls"]):
            problems.append(f"tool-call count mismatch: {root}")
    return {
        "ok": not problems,
        "cells": len(cells),
        "tool_calls": sum(int(row["tool_calls"]) for row in cells),
        "logical_bytes": sum(path.stat().st_size for path in output.rglob("*") if path.is_file()),
        "problems": problems,
    }


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--export", action="store_true")
    mode.add_argument("--verify", action="store_true")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.dry_run:
        cells = build_cells()
        print(
            json.dumps(
                {
                    "cells": len(cells),
                    "tool_calls": sum(len(cell.calls) for cell in cells),
                    "reasoning_items": sum(len(cell.decisions) for cell in cells),
                    "cells_without_tool_calls": sum(not cell.calls for cell in cells),
                    "frameworks_without_tool_calls": sorted(
                        {
                            cell.framework
                            for cell in cells
                            if not cell.calls
                        }
                    ),
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0
    if args.export:
        print(json.dumps(export(args.output), ensure_ascii=False, indent=2))
        return 0
    result = verify(args.output)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())

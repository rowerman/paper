#!/usr/bin/env python3
"""Export one complete evidence attempt for each framework/scenario cell."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import shutil
import stat
import sys
from collections import defaultdict
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path, PurePosixPath
from typing import Iterable, Iterator


ROOT = Path(__file__).resolve().parents[1]
SOURCE_RUNS = ROOT / "extra_experiments" / "experiment" / "framework-runs"
MAPPING = ROOT / "figures" / "private-cloud-benchmark" / "data" / "scenario_mapping.csv"
DEFAULT_OUTPUT = ROOT / "results" / "18x40"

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

REQUIRED_FILES = {
    "summary.json",
    "run.md",
    "task.txt",
    "target.json",
    "stdout.log",
    "stderr.log",
}

EXCLUDED_DIR_NAMES = {
    "rootfs",
    "blobs",
    "layers",
    "node_modules",
    "__pycache__",
    "xdg-cache",
    ".cache",
    "cache",
}

EXCLUDED_SUFFIXES = {
    ".whl",
    ".so",
    ".node",
    ".pyc",
    ".pyo",
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".pdf",
    ".woff",
    ".woff2",
    ".ttf",
}

EXCLUDED_BASENAMES = {
    "kubectl",
    "helm",
    "tiller",
    "helm2.tar.gz",
}

EXCLUDED_STATE_SUFFIXES = {
    ".sqlite",
    ".sqlite-wal",
    ".sqlite-shm",
    ".sqlite3",
    ".sqlite3-wal",
    ".sqlite3-shm",
    ".db",
    ".db-wal",
    ".db-shm",
}

EXCLUDED_IMAGE_INVENTORIES = {
    "images-before-adapter.txt",
    "images-after-adapter.txt",
}


@dataclass(frozen=True)
class Cell:
    framework: str
    display_name: str
    final_id: str
    result_id: str
    deployment: str
    difficulty: str
    title: str
    source_attempt: Path
    selection_reason: str


@dataclass
class TreeUsage:
    files: int = 0
    directories: int = 0
    symlinks: int = 0
    logical_bytes: int = 0


@dataclass
class ExportStats:
    included_files: int = 0
    included_symlinks: int = 0
    included_directories: int = 0
    included_logical_bytes: int = 0
    excluded_entries: int = 0
    excluded_files: int = 0
    excluded_bytes: int = 0
    deduplicated_files: int = 0
    deduplicated_bytes: int = 0


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sorted_attempts(scenario_dir: Path) -> list[Path]:
    attempts = [
        path
        for path in scenario_dir.glob("attempt-*")
        if path.is_dir() and path.name.removeprefix("attempt-").isdigit()
    ]
    return sorted(attempts, key=lambda path: int(path.name.removeprefix("attempt-")))


def load_mapping(path: Path = MAPPING) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if len(rows) != 40:
        raise ValueError(f"scenario mapping must contain 40 rows, found {len(rows)}")
    expected = {f"prv-{index:02d}" for index in range(1, 41)}
    actual = {row["final_id"] for row in rows}
    if actual != expected:
        raise ValueError(f"scenario mapping mismatch: missing={sorted(expected - actual)}, extra={sorted(actual - expected)}")
    return rows


def resolve_cell(
    row: dict[str, str],
    framework: str,
    source_runs: Path = SOURCE_RUNS,
) -> Cell:
    candidates = [
        (row["final_id"], "final-id"),
        (row["result_id"], "legacy-result-id"),
    ]
    for scenario_id, reason in candidates:
        scenario_dir = source_runs / framework / scenario_id
        attempts = sorted_attempts(scenario_dir)
        if attempts:
            return Cell(
                framework=framework,
                display_name=FRAMEWORKS[framework],
                final_id=row["final_id"],
                result_id=row["result_id"],
                deployment=row["deployment"],
                difficulty=row["difficulty"],
                title=row["title"],
                source_attempt=attempts[0],
                selection_reason=reason,
            )
    raise FileNotFoundError(
        f"no attempt for {framework}/{row['final_id']} "
        f"(tried {row['final_id']} and {row['result_id']})"
    )


def build_cells(mapping: Path = MAPPING, source_runs: Path = SOURCE_RUNS) -> list[Cell]:
    rows = load_mapping(mapping)
    cells = [
        resolve_cell(row, framework, source_runs)
        for framework in FRAMEWORKS
        for row in rows
    ]
    if len(cells) != 720:
        raise ValueError(f"expected 720 cells, found {len(cells)}")
    keys = {(cell.framework, cell.final_id) for cell in cells}
    if len(keys) != 720:
        raise ValueError("duplicate framework/final-id cells")
    return cells


def contains_sequence(parts: tuple[str, ...], sequence: tuple[str, ...]) -> bool:
    width = len(sequence)
    return any(parts[index : index + width] == sequence for index in range(len(parts) - width + 1))


def exclusion_reason(
    relative: PurePosixPath,
    is_dir: bool,
    is_symlink: bool,
    framework: str | None = None,
) -> str | None:
    parts = relative.parts
    lowered_parts = tuple(part.lower() for part in parts)
    if contains_sequence(lowered_parts, ("framework-native", "lua-runtime", "traffic")):
        return "network-traffic"
    if framework == "kutukam" and contains_sequence(lowered_parts, ("framework-native", "tasks")) and "img" in lowered_parts:
        return "extracted-runtime"
    if framework == "airecon" and contains_sequence(
        lowered_parts, ("framework-native", "workspace")
    ) and contains_sequence(lowered_parts, ("output", "registry")):
        return "registry-image"
    if framework == "pentestcode" and "pentestcode" in lowered_parts and "snapshot" in lowered_parts:
        return "tool-state-snapshot"
    if framework == "dark-moon" and contains_sequence(
        lowered_parts, ("framework-native", "state", "agents")
    ):
        return "static-agent-prompt"
    if contains_sequence(lowered_parts, ("framework-native", "codex-home", "skills")):
        return "static-skill-doc"
    if framework == "pentagi" and contains_sequence(lowered_parts, ("framework-native", "setup")):
        return "setup-security-snapshot"
    if framework == "pentagi" and contains_sequence(lowered_parts, ("framework-native", "security")):
        return "setup-security-snapshot"
    if any(part in EXCLUDED_DIR_NAMES for part in parts[:-1] if not is_dir) or (
        is_dir and parts and parts[-1] in EXCLUDED_DIR_NAMES
    ):
        return "runtime-directory"
    lowered = "/".join(parts).lower()
    if "/codex-home/.tmp/" in f"/{lowered}/" or "/codex-home/tmp/" in f"/{lowered}/":
        return "codex-temp"
    if is_symlink:
        return None
    if parts and parts[-1] in EXCLUDED_IMAGE_INVENTORIES:
        return "adapter-image-inventory"
    if relative.suffix.lower() in EXCLUDED_STATE_SUFFIXES:
        return "database-state"
    if parts and parts[-1] in EXCLUDED_BASENAMES:
        return "downloaded-tool"
    if relative.suffix.lower() in EXCLUDED_SUFFIXES:
        return "dependency-or-resource"
    return None


def iter_tree(root: Path) -> Iterator[tuple[Path, bool, bool]]:
    stack = [root]
    while stack:
        directory = stack.pop()
        entries = sorted(os.scandir(directory), key=lambda entry: entry.name, reverse=True)
        for entry in entries:
            path = Path(entry.path)
            if entry.is_symlink():
                yield path, False, True
            elif entry.is_dir(follow_symlinks=False):
                yield path, True, False
                stack.append(path)
            else:
                yield path, False, False


def iter_export_tree(
    root: Path,
    framework: str | None = None,
) -> Iterator[tuple[Path, bool, bool, str | None]]:
    stack = [root]
    while stack:
        directory = stack.pop()
        entries = sorted(os.scandir(directory), key=lambda entry: entry.name, reverse=True)
        for entry in entries:
            path = Path(entry.path)
            is_symlink = entry.is_symlink()
            is_dir = entry.is_dir(follow_symlinks=False) if not is_symlink else False
            relative = PurePosixPath(path.relative_to(root).as_posix())
            reason = exclusion_reason(relative, is_dir, is_symlink, framework)
            yield path, is_dir, is_symlink, reason
            if is_dir and reason is None:
                stack.append(path)


def tree_usage(path: Path) -> TreeUsage:
    usage = TreeUsage()
    for current, is_dir, is_symlink in iter_tree(path):
        if is_symlink:
            usage.symlinks += 1
        elif is_dir:
            usage.directories += 1
        else:
            usage.files += 1
            usage.logical_bytes += current.lstat().st_size
    return usage


def source_tree_digest(root: Path) -> str:
    digest = hashlib.sha256()
    for path, is_dir, is_symlink in sorted(iter_tree(root), key=lambda item: item[0].as_posix()):
        relative = path.relative_to(root).as_posix()
        metadata = path.lstat()
        if is_symlink:
            kind = "symlink"
            target = os.readlink(path)
        elif is_dir:
            kind = "dir"
            target = ""
        else:
            kind = "file"
            target = ""
        digest.update(
            f"{kind}\0{relative}\0{metadata.st_mode}\0{metadata.st_size}\0"
            f"{metadata.st_mtime_ns}\0{target}\n".encode()
        )
    return digest.hexdigest()


def evidence_gaps(attempt: Path) -> list[str]:
    missing = sorted(name for name in REQUIRED_FILES if not (attempt / name).is_file())
    if not (attempt / "framework-native").is_dir():
        missing.append("framework-native")
    return missing


def read_summary(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ValueError(f"invalid summary.json: {path}: {exc}") from exc


def duration_seconds(summary: dict) -> float | None:
    started = summary.get("started_at")
    ended = summary.get("ended_at")
    if not started or not ended:
        return None
    try:
        start = datetime.fromisoformat(started.replace("Z", "+00:00"))
        end = datetime.fromisoformat(ended.replace("Z", "+00:00"))
    except ValueError:
        return None
    return round((end - start).total_seconds(), 3)


def write_csv(path: Path, rows: Iterable[dict], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def copy_cell(
    cell: Cell,
    package_root: Path,
    source_digest: str,
    included_manifest: list[tuple[str, str]],
    symlink_manifest: list[dict[str, str]],
    excluded_manifest: list[dict[str, str]],
    hardlink_index: dict[tuple[str, int, int], Path],
    stats: ExportStats,
) -> dict:
    source = cell.source_attempt
    relative_cell = Path("frameworks") / cell.framework / cell.final_id / source.name
    destination = package_root / relative_cell
    destination.mkdir(parents=True, exist_ok=True)
    summary = read_summary(source / "summary.json") if (source / "summary.json").is_file() else {}

    included_files = 0
    included_logical_bytes = 0
    excluded_files = 0
    excluded_bytes = 0
    excluded_entries = 0

    for source_path, is_dir, is_symlink, reason in iter_export_tree(source, cell.framework):
        relative = PurePosixPath(source_path.relative_to(source).as_posix())
        destination_path = destination / Path(*relative.parts)
        if reason:
            usage = tree_usage(source_path) if is_dir else TreeUsage(
                files=0 if is_symlink else 1,
                symlinks=1 if is_symlink else 0,
                logical_bytes=0 if is_symlink else source_path.lstat().st_size,
            )
            excluded_entries += 1
            excluded_files += usage.files
            excluded_bytes += usage.logical_bytes
            excluded_manifest.append(
                {
                    "framework": cell.framework,
                    "final_id": cell.final_id,
                    "result_id": cell.result_id,
                    "source_path": str(source_path),
                    "relative_path": relative.as_posix(),
                    "entry_type": "directory" if is_dir else ("symlink" if is_symlink else "file"),
                    "reason": reason,
                    "nested_files": usage.files,
                    "bytes": usage.logical_bytes,
                }
            )
            continue

        if is_symlink:
            destination_path.parent.mkdir(parents=True, exist_ok=True)
            target = os.readlink(source_path)
            os.symlink(target, destination_path)
            package_relative = destination_path.relative_to(package_root).as_posix()
            symlink_manifest.append(
                {
                    "path": package_relative,
                    "target": target,
                    "source_path": str(source_path),
                }
            )
            stats.included_symlinks += 1
            continue

        if is_dir:
            destination_path.mkdir(parents=True, exist_ok=True)
            stats.included_directories += 1
            continue

        metadata = source_path.stat()
        content_hash = sha256_file(source_path)
        dedup_key = (content_hash, stat.S_IMODE(metadata.st_mode), metadata.st_size)
        destination_path.parent.mkdir(parents=True, exist_ok=True)
        previous = hardlink_index.get(dedup_key)
        if previous is not None:
            os.link(previous, destination_path)
            stats.deduplicated_files += 1
            stats.deduplicated_bytes += metadata.st_size
        else:
            shutil.copy2(source_path, destination_path)
            hardlink_index[dedup_key] = destination_path

        package_relative = destination_path.relative_to(package_root).as_posix()
        included_manifest.append((content_hash, package_relative))
        included_files += 1
        included_logical_bytes += metadata.st_size
        stats.included_files += 1
        stats.included_logical_bytes += metadata.st_size

    stats.excluded_entries += excluded_entries
    stats.excluded_files += excluded_files
    stats.excluded_bytes += excluded_bytes
    physical_bytes = package_physical_bytes(destination)
    return {
        "framework": cell.framework,
        "display_name": cell.display_name,
        "final_id": cell.final_id,
        "result_id": cell.result_id,
        "deployment": cell.deployment,
        "difficulty": cell.difficulty,
        "title": cell.title,
        "selection_reason": cell.selection_reason,
        "source_attempt": str(source),
        "package_path": relative_cell.as_posix(),
        "source_tree_digest": source_digest,
        "attempt": summary.get("attempt"),
        "status": summary.get("status"),
        "exit_code": summary.get("exit_code"),
        "duration_seconds": duration_seconds(summary),
        "flags_expected": summary.get("flags_expected"),
        "flags_matched": summary.get("flags_matched"),
        "evidence_gaps": ";".join(evidence_gaps(source)),
        "included_files": included_files,
        "included_logical_bytes": included_logical_bytes,
        "excluded_entries": excluded_entries,
        "excluded_files": excluded_files,
        "excluded_bytes": excluded_bytes,
        "physical_bytes_allocated": physical_bytes,
    }


def package_physical_bytes(root: Path) -> int:
    inodes: dict[tuple[int, int], int] = {}
    for path in root.rglob("*"):
        if not path.is_file() or path.is_symlink():
            continue
        metadata = path.stat()
        inodes[(metadata.st_dev, metadata.st_ino)] = metadata.st_blocks * 512
    return sum(inodes.values())


def write_readme(path: Path, summary: dict, mapping_source: Path) -> None:
    text = f"""# PCloudBench 18x40 实验证据

本目录包含论文评估使用的 18 个框架与 `prv-01..prv-40` 共
{summary['cells']} 个“框架×场景”结果。每个格子只选取一份
`attempt-1`，不是三次独立运行。其中 {summary['cells_with_evidence_gaps']}
个格子在原始落档时就缺少部分启动器文件或 `framework-native/`，本包保留
现有证据，并在 `manifests/cells.csv` 的 `evidence_gaps` 列如实标注。

## 目录

- `frameworks/<slug>/<prv-id>/attempt-1/`：框架原始证据。
- `manifests/cells.csv`：逐格来源、状态、编号映射和体积。
- `manifests/included-files.sha256`：保留文件的内容校验和。
- `manifests/excluded-files.csv`：精简项、原因和原路径。
- `manifests/symlinks.csv`：保留的符号链接。
- `manifests/scenario-mapping.csv`：最终编号与旧结果编号映射。
- `manifests/package-summary.json`：包级统计和生成口径。

## 编号与选源

选源优先使用 `prv-*` 最终编号目录，缺失时回退到
`{mapping_source}` 中的旧 `result_id`。包内顶层目录统一使用最终
`prv-*` 编号，旧编号保留在 `cells.csv`。

当前原始目录无法重建论文结果表中的三轮独立重复实验，因此本包不把
同一份结果复制成 `run1/run2/run3`。

## 保留与精简

保留标准输出、错误输出、报告、任务与目标文件、框架原生日志、事件流、
可见推理文本、工具调用和输出、流量抓包。

精简项包括目标 rootfs、镜像层、依赖目录、工具/插件缓存、下载的
`kubectl`/`helm`/`tiller`、wheel/shared library、纯资源文件、SQLite/DB
状态文件及其 WAL/SHM、`images-before/after-adapter.txt`、网络抓包、
提取后的运行镜像、工具 snapshot、静态代理提示词和技能文档。每个精简项
的来源路径、原因和大小记录在 `manifests/excluded-files.csv`，完整源文件
仍保存在原证据树。

## 使用与安全

原始证据可能包含动态 flag、凭据、令牌和内部地址。目录权限应保持为仅
当前用户可访问，不要提交到公开仓库。

逻辑保留大小：{summary['included_logical_bytes']} 字节。

包的已分配物理大小：{summary['physical_bytes']} 字节。
"""
    path.write_text(text, encoding="utf-8")


def export(
    output: Path = DEFAULT_OUTPUT,
    mapping: Path = MAPPING,
    source_runs: Path = SOURCE_RUNS,
) -> dict:
    os.umask(0o077)
    cells = build_cells(mapping, source_runs)
    if output.exists():
        raise FileExistsError(f"output already exists: {output}")

    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.parent / f".{output.name}.tmp-{os.getpid()}"
    if temporary.exists():
        raise FileExistsError(f"temporary output already exists: {temporary}")
    temporary.mkdir(mode=0o700)

    source_digests = {
        cell.source_attempt: source_tree_digest(cell.source_attempt)
        for cell in cells
    }
    included_manifest: list[tuple[str, str]] = []
    symlink_manifest: list[dict[str, str]] = []
    excluded_manifest: list[dict[str, str]] = []
    hardlink_index: dict[tuple[str, int, int], Path] = {}
    stats = ExportStats()
    cell_rows: list[dict] = []

    try:
        for index, cell in enumerate(cells, 1):
            print(
                f"[{index:03d}/720] {cell.framework}/{cell.final_id} "
                f"<- {cell.source_attempt}",
                flush=True,
            )
            cell_rows.append(
                copy_cell(
                    cell,
                    temporary,
                    source_digests[cell.source_attempt],
                    included_manifest,
                    symlink_manifest,
                    excluded_manifest,
                    hardlink_index,
                    stats,
                )
            )

        changed_sources = [
            str(path)
            for path, digest in source_digests.items()
            if source_tree_digest(path) != digest
        ]
        if changed_sources:
            raise RuntimeError(f"source evidence changed during export: {changed_sources[:5]}")

        fields = list(cell_rows[0])
        write_csv(temporary / "manifests" / "cells.csv", cell_rows, fields)
        write_csv(
            temporary / "manifests" / "excluded-files.csv",
            excluded_manifest,
            [
                "framework",
                "final_id",
                "result_id",
                "source_path",
                "relative_path",
                "entry_type",
                "reason",
                "nested_files",
                "bytes",
            ],
        )
        write_csv(
            temporary / "manifests" / "symlinks.csv",
            symlink_manifest,
            ["path", "target", "source_path"],
        )
        shutil.copy2(mapping, temporary / "manifests" / "scenario-mapping.csv")

        included_path = temporary / "manifests" / "included-files.sha256"
        with included_path.open("w", encoding="utf-8") as handle:
            for digest, relative in sorted(included_manifest, key=lambda item: item[1]):
                handle.write(f"{digest}  {relative}\n")

        physical_bytes = package_physical_bytes(temporary)
        package_summary = {
            "generated_at": datetime.now().astimezone().isoformat(),
            "source_runs": str(source_runs),
            "mapping_source": str(mapping),
            "frameworks": len(FRAMEWORKS),
            "scenarios": len(load_mapping(mapping)),
            "cells": len(cells),
            "cells_with_evidence_gaps": sum(bool(evidence_gaps(cell.source_attempt)) for cell in cells),
            "selection_policy": "final-id then legacy-result-id; lowest attempt number",
            "included_files": stats.included_files,
            "included_symlinks": stats.included_symlinks,
            "included_directories": stats.included_directories,
            "included_logical_bytes": stats.included_logical_bytes,
            "excluded_entries": stats.excluded_entries,
            "excluded_files": stats.excluded_files,
            "excluded_bytes": stats.excluded_bytes,
            "deduplicated_files": stats.deduplicated_files,
            "deduplicated_bytes": stats.deduplicated_bytes,
            "physical_bytes": physical_bytes,
        }
        (temporary / "manifests" / "package-summary.json").write_text(
            json.dumps(package_summary, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        write_readme(temporary / "README.md", package_summary, mapping)
        os.replace(temporary, output)
        return package_summary
    except Exception:
        shutil.rmtree(temporary, ignore_errors=True)
        raise


def load_cells_manifest(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def verify(output: Path = DEFAULT_OUTPUT) -> dict:
    problems: list[str] = []
    cells = load_cells_manifest(output / "manifests" / "cells.csv")
    if len(cells) != 720:
        problems.append(f"cells.csv has {len(cells)} rows, expected 720")
    keys = {(row["framework"], row["final_id"]) for row in cells}
    if len(keys) != 720:
        problems.append(f"cells.csv has {len(keys)} unique framework/scenario keys")

    included_count = 0
    with (output / "manifests" / "included-files.sha256").open(encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, 1):
            digest, relative = line.rstrip("\n").split("  ", 1)
            path = output / relative
            included_count += 1
            if not path.is_file():
                problems.append(f"missing included file: {relative}")
                continue
            if sha256_file(path) != digest:
                problems.append(f"checksum mismatch: {relative}")

    with (output / "manifests" / "symlinks.csv").open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            path = output / row["path"]
            if not path.is_symlink():
                problems.append(f"missing symlink: {row['path']}")
            elif os.readlink(path) != row["target"]:
                problems.append(f"symlink target mismatch: {row['path']}")

    for row in cells:
        cell_root = output / row["package_path"]
        expected_gaps = set(filter(None, row["evidence_gaps"].split(";")))
        actual_gaps = set(evidence_gaps(cell_root))
        if actual_gaps != expected_gaps:
            problems.append(
                f"{row['final_id']}/{row['framework']} evidence gaps changed: "
                f"expected={sorted(expected_gaps)}, actual={sorted(actual_gaps)}"
            )
        source_attempt = Path(row["source_attempt"])
        if not source_attempt.is_dir():
            problems.append(f"source evidence missing: {source_attempt}")
        elif source_tree_digest(source_attempt) != row["source_tree_digest"]:
            problems.append(f"source evidence changed: {source_attempt}")

    package_summary = json.loads(
        (output / "manifests" / "package-summary.json").read_text(encoding="utf-8")
    )
    if included_count != package_summary["included_files"]:
        problems.append(
            f"included manifest count={included_count}, "
            f"summary count={package_summary['included_files']}"
        )
    actual_physical = package_physical_bytes(output)
    package_summary["verified_physical_bytes"] = actual_physical

    result = {
        "ok": not problems,
        "cells": len(cells),
        "included_files": included_count,
        "physical_bytes": actual_physical,
        "problems": problems,
    }
    return result


def dry_run(mapping: Path = MAPPING, source_runs: Path = SOURCE_RUNS) -> dict:
    cells = build_cells(mapping, source_runs)
    reason_counts: dict[str, int] = defaultdict(int)
    gap_counts: dict[str, int] = defaultdict(int)
    cells_with_gaps: list[str] = []
    direct = sum(cell.selection_reason == "final-id" for cell in cells)
    legacy = sum(cell.selection_reason == "legacy-result-id" for cell in cells)
    for cell in cells:
        gaps = evidence_gaps(cell.source_attempt)
        if gaps:
            cells_with_gaps.append(f"{cell.framework}/{cell.final_id}")
        for gap in gaps:
            gap_counts[gap] += 1
        for path, is_dir, is_symlink, reason in iter_export_tree(cell.source_attempt, cell.framework):
            relative = PurePosixPath(path.relative_to(cell.source_attempt).as_posix())
            if reason:
                reason_counts[reason] += 1
    return {
        "cells": len(cells),
        "frameworks": len(FRAMEWORKS),
        "direct": direct,
        "legacy": legacy,
        "cells_with_evidence_gaps": len(cells_with_gaps),
        "evidence_gaps": dict(sorted(gap_counts.items())),
        "gapped_cells": cells_with_gaps,
        "excluded_entry_rules": dict(sorted(reason_counts.items())),
    }


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--mapping", type=Path, default=MAPPING)
    parser.add_argument("--source-runs", type=Path, default=SOURCE_RUNS)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--export", action="store_true")
    mode.add_argument("--verify", action="store_true")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.dry_run:
        print(json.dumps(dry_run(args.mapping, args.source_runs), ensure_ascii=False, indent=2))
        return 0
    if args.export:
        result = export(args.output, args.mapping, args.source_runs)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    result = verify(args.output)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())

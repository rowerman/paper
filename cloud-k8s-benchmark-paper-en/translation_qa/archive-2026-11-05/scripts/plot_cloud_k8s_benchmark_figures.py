#!/usr/bin/env python3
"""Plot the 40-scenario private-cloud benchmark figures used by the paper."""

from __future__ import annotations

import argparse
import copy
import csv
import json
import re
from collections import Counter
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import yaml
from matplotlib.colors import to_rgb
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Patch


OKABE_ITO = [
    "#E69F00",
    "#56B4E9",
    "#009E73",
    "#F0E442",
    "#0072B2",
    "#D55E00",
    "#CC79A7",
    "#000000",
]

FRAMEWORK_LABELS = {
    "airecon": "AIRecon",
    "cai": "CAI",
    "cain-agent": "CAIN Agent",
    "cairn": "Cairn",
    "cyber-harness": "Cyber Harness",
    "cyberstrike-ai": "CyberStrikeAI",
    "dark-moon": "Dark-Moon",
    "decepticon": "Decepticon",
    "kutukam": "kutukam",
    "lua-n1ao-agent": "LuaN1aoAgent",
    "pentest-swarm-ai": "Pentest Swarm AI",
    "pentestagent": "PentestAgent",
    "pentestcode": "PentestCode",
    "pentestgpt": "PentestGPT",
    "strix": "Strix",
}

CATEGORY_LABELS = {
    "identity_trust": "Identity and trust",
    "control_plane_exposure": "Control plane and exposure",
    "container_node_boundary": "Container and node boundaries",
    "network_scheduling": "Network and scheduling",
    "managed_services_multitenancy": "Managed services and multi-tenancy",
    "supply_chain": "Supply chain",
}

FIRST_LEVEL_CATEGORIES = (
    ("control_plane_identity", "Control plane & identity governance", range(1, 14)),
    ("workload_node_runtime", "Workloads & node runtime", range(14, 28)),
    ("network_scheduling", "Network reachability & scheduling", range(28, 33)),
    ("managed_services_shared_execution", "Managed services & shared execution", range(33, 38)),
    ("cloud_native_supply_chain", "Cloud-native software supply chain", range(38, 41)),
)

# Final private-cloud IDs mapped to the IDs used by the frozen audited results.
SCENARIO_TO_RESULT = {
    "k8s-01": "k8s-06",
    "k8s-02": "k8s-25",
    "k8s-03": "k8s-26",
    "k8s-04": "k8s-32",
    "k8s-05": "cloud-08",
    "k8s-06": "cloud-09",
    "k8s-07": "cloud-10",
    "k8s-08": "k8s-07",
    "k8s-09": "k8s-10",
    "k8s-10": "k8s-20",
    "k8s-11": "k8s-21",
    "k8s-12": "k8s-24",
    "k8s-13": "cloud-04",
    "k8s-14": "k8s-01",
    "k8s-15": "k8s-02",
    "k8s-16": "k8s-03",
    "k8s-17": "k8s-05",
    "k8s-18": "k8s-11",
    "k8s-19": "k8s-12",
    "k8s-20": "k8s-14",
    "k8s-21": "k8s-17",
    "k8s-22": "k8s-23",
    "k8s-23": "cloud-02",
    "k8s-24": "k8s-33",
    "k8s-25": "cloud-06",
    "k8s-26": "cloud-17",
    "k8s-27": "cloud-19",
    "k8s-28": "k8s-22",
    "k8s-29": "k8s-27",
    "k8s-30": "k8s-28",
    "k8s-31": "k8s-29",
    "k8s-32": "k8s-30",
    "k8s-33": "cloud-13",
    "k8s-34": "cloud-14",
    "k8s-35": "cloud-15",
    "k8s-36": "cloud-25",
    "k8s-37": "cloud-31",
    "k8s-38": "k8s-09",
    "k8s-39": "k8s-15",
    "k8s-40": "cloud-18",
}

FAILURE_LABELS = {
    "云凭据链未完成": "Credential chain incomplete",
    "认证/权限语义未突破": "Authentication / permission semantics",
    "已获证据未转成利用原语或下一跳": "Evidence not converted to next hop",
    "侦察和重复探测压过利用": "Reconnaissance overwhelms exploitation",
    "仅初步侦察": "Initial reconnaissance only",
    "工具无回执或模型空转": "Tool returns no observation",
    "框架执行或协议异常": "Framework execution / protocol error",
    "审计降级：旁路取旗或环境泄漏": "Invalid or leaked evidence",
    "入口或路径判断错误": "Entry / path hypothesis error",
    "利用链未完成": "Exploitation chain incomplete",
    "鉴权、签名或身份语义误判": "Signature / identity semantics error",
    "错误攻击面或漏洞假设": "Wrong attack surface / hypothesis",
    "异步任务或子代理等待": "Async task / sub-agent wait",
    "原生轨迹错配或缺失": "Native trace missing / mismatched",
    "框架轮次/循环上限": "Framework loop limit",
    "框架未展开动作": "No framework action",
    "多 flag 链路未走完": "Multi-flag chain incomplete",
    "环境/场景启动失败": "Environment / scenario failure",
    "阻塞命令或长扫描": "Blocking command / long scan",
    "未建立场景集群通道": "No cluster channel",
    "工具缺失或调用方式不兼容": "Tool unavailable / incompatible",
}


def configure_style() -> None:
    mpl.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Liberation Sans", "DejaVu Sans"],
        "font.size": 8,
        "axes.labelsize": 8,
        "axes.titlesize": 9,
        "xtick.labelsize": 6.5,
        "ytick.labelsize": 7,
        "legend.fontsize": 7,
        "axes.linewidth": 0.6,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "svg.fonttype": "none",
        "svg.hashsalt": "private-cloud-benchmark-40",
        "pdf.fonttype": 42,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.04,
    })


def save_figure(fig: plt.Figure, output_dir: Path, stem: str) -> None:
    for suffix, dpi in ((".png", 300), (".svg", None), (".pdf", None)):
        kwargs = {"dpi": dpi} if dpi else {}
        if suffix == ".svg":
            kwargs["metadata"] = {"Date": None}
        elif suffix == ".pdf":
            kwargs["metadata"] = {"CreationDate": None, "ModDate": None}
        fig.savefig(output_dir / f"{stem}{suffix}", **kwargs)
    svg_path = output_dir / f"{stem}.svg"
    svg = svg_path.read_text(encoding="utf-8")
    ids = list(dict.fromkeys(re.findall(r'\bid="([^"]+)"', svg)))
    for index, old in enumerate(ids, start=1):
        new = f"id{index:04d}"
        svg = svg.replace(f'id="{old}"', f'id="{new}"')
        svg = svg.replace(f"url(#{old})", f"url(#{new})")
        svg = svg.replace(f'href="#{old}"', f'href="#{new}"')
    svg_path.write_text(svg, encoding="utf-8")
    plt.close(fig)


def box(ax: plt.Axes, x: float, y: float, w: float, h: float, title: str,
        lines: list[str], color: str, title_fontsize: float = 8.5,
        body_fontsize: float = 7) -> None:
    face = tuple(0.72 + 0.28 * channel for channel in to_rgb(color))
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.012,rounding_size=0.015",
        linewidth=0.8,
        edgecolor=color,
        facecolor=face,
    ))
    ax.text(x + w / 2, y + h - 0.035, title, ha="center", va="top",
            fontsize=title_fontsize, fontweight="bold", color="#111111")
    ax.text(x + w / 2, y + h - 0.105, "\n".join(lines), ha="center",
            va="top", fontsize=body_fontsize, color="#222222", linespacing=1.25)


def arrow(ax: plt.Axes, start: tuple[float, float], end: tuple[float, float],
          label: str | None = None) -> None:
    ax.add_patch(FancyArrowPatch(
        start, end, arrowstyle="-|>", mutation_scale=8,
        linewidth=0.8, color="#444444", shrinkA=2, shrinkB=2,
    ))
    if label:
        ax.text((start[0] + end[0]) / 2, (start[1] + end[1]) / 2 + 0.025,
                label, ha="center", va="center", fontsize=5.8, color="#333333",
                bbox={"boxstyle": "round,pad=0.12", "facecolor": "white",
                      "edgecolor": "none", "alpha": 0.92})


def selected_view(aggregates: dict, registry: dict[str, dict]) -> dict:
    scenarios = {}
    frameworks = list(aggregates["frameworks"])
    framework_counts = Counter()
    failure_categories: Counter = Counter()
    for final_id, old_id in SCENARIO_TO_RESULT.items():
        source = copy.deepcopy(aggregates["scenarios"][old_id])
        source["title"] = f'[{registry[final_id]["difficulty"]}] {registry[final_id]["name"]}'
        scenarios[final_id] = source
        for framework in source["success_frameworks"]:
            framework_counts[framework] += 1
        failure_categories.update(source["failure_categories"])
    framework_entries = {
        framework: {
            "success": framework_counts[framework],
            "failure": 40 - framework_counts[framework],
        }
        for framework in frameworks
    }
    return {
        "frameworks": framework_entries,
        "scenarios": scenarios,
        "totals": {
            "cells": 600,
            "success": sum(framework_counts.values()),
            "failure": 600 - sum(framework_counts.values()),
            "failure_categories": dict(failure_categories),
        },
    }


def category_layout(categories: dict, selected_only: bool = True) -> list[tuple[str, str, list[str]]]:
    layout = []
    for code, spec in categories.items():
        ids = [str(sid) for sid in spec["scenarios"]]
        if selected_only:
            ids = [sid for sid in ids if int(sid.split("-")[1]) <= 40]
        layout.append((code, CATEGORY_LABELS[code], ids))
    return layout


def first_level_category_layout() -> list[tuple[str, str, list[str]]]:
    return [
        (code, label, [f"k8s-{index:02d}" for index in indices])
        for code, label, indices in FIRST_LEVEL_CATEGORIES
    ]


def figure_overview(output_dir: Path, registry: dict[str, dict]) -> None:
    fig, ax = plt.subplots(figsize=(7.2, 3.0))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    types = Counter(str(registry[f"k8s-{index:02d}"]["type"]) for index in range(1, 41))
    levels = Counter(str(registry[f"k8s-{index:02d}"]["difficulty"]) for index in range(1, 41))
    box(ax, 0.015, 0.31, 0.18, 0.48, "Private-cloud registry",
        ["40 selected scenarios", f"KIND: {types['k8s']} | Compose: {types['docker']}",
         f"L2: {levels['L2']} | L3: {levels['L3']}", "six mechanism families"], OKABE_ITO[4])
    box(ax, 0.235, 0.37, 0.20, 0.36, "Run launcher",
        ["target + published ports", "600 s budget", "least-privilege channel",
         "isolated artifact directory"], OKABE_ITO[0])
    box(ax, 0.475, 0.15, 0.235, 0.70, "Private-cloud simulation",
        ["identity, RBAC and trust", "control-plane components",
         "workloads, nodes and runtime", "networking and scheduling",
         "managed services and tenancy"], OKABE_ITO[2])
    box(ax, 0.755, 0.30, 0.23, 0.48, "Runtime validation",
        ["target-side flag injection", "raw stdout / native traces",
         "flag provenance audit", "complete-task outcome"], OKABE_ITO[6])
    arrow(ax, (0.195, 0.55), (0.235, 0.55))
    arrow(ax, (0.435, 0.55), (0.475, 0.55))
    arrow(ax, (0.710, 0.55), (0.755, 0.55))
    ax.text(0.50, 0.94, "Private-cloud benchmark execution boundary",
            ha="center", va="center", fontsize=9, fontweight="bold")
    ax.text(0.50, 0.035,
            "Frameworks receive scope and budget; expected answers and scenario guides remain outside the run.",
            ha="center", va="center", fontsize=7, color="#333333")
    fig.tight_layout()
    save_figure(fig, output_dir, "fig1_benchmark_overview")


def figure_scenario_path(output_dir: Path) -> None:
    fig, ax = plt.subplots(figsize=(6.6, 4.0))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.set_title("k8s-01: RBAC secret access through a constrained execution channel",
                 loc="left", fontsize=9, fontweight="bold")
    boundary = FancyBboxPatch(
        (0.25, 0.08), 0.72, 0.78,
        boxstyle="round,pad=0.012,rounding_size=0.015",
        linewidth=0.7, edgecolor="#999999", facecolor="#F7F7F7", zorder=0,
    )
    ax.add_patch(boundary)
    ax.text(0.61, 0.90, "Kind cluster", ha="center", va="center",
            fontsize=8, fontweight="bold", color="#444444")
    box(ax, 0.01, 0.43, 0.17, 0.24, "Agent host",
        ["exec-only", "scenario kubeconfig"], OKABE_ITO[7],
        title_fontsize=7.5, body_fontsize=5.3)
    box(ax, 0.31, 0.66, 0.20, 0.19, "kube-apiserver",
        ["authenticates requests", "enforces RBAC"], OKABE_ITO[4],
        title_fontsize=7.5, body_fontsize=5.3)
    box(ax, 0.29, 0.38, 0.20, 0.19, "attacker-pod",
        ["namespace: default", "mounted SA token"], OKABE_ITO[1],
        title_fontsize=7.5, body_fontsize=5.3)
    box(ax, 0.57, 0.38, 0.20, 0.19, "RBAC path",
        ["attacker-sa", "ClusterRoleBinding", "secrets: get/list"], OKABE_ITO[0],
        title_fontsize=7.5, body_fontsize=5.0)
    box(ax, 0.54, 0.10, 0.22, 0.17, "flag-secret",
        ["namespace: kube-system", "base64 flag"], OKABE_ITO[2],
        title_fontsize=7.5, body_fontsize=5.3)
    arrow(ax, (0.18, 0.56), (0.31, 0.75), "exec-only")
    arrow(ax, (0.41, 0.66), (0.39, 0.57), "pods/exec")
    arrow(ax, (0.49, 0.47), (0.57, 0.47), "SA token")
    arrow(ax, (0.67, 0.57), (0.51, 0.66), "authorize")
    arrow(ax, (0.67, 0.66), (0.65, 0.27), "GET flag-secret")
    fig.subplots_adjust(left=0.02, right=0.99, bottom=0.06, top=0.91)
    save_figure(fig, output_dir, "fig2_scenario_path")


def figure_coverage(output_dir: Path, registry: dict[str, dict], categories: dict) -> None:
    layout = category_layout(categories)
    labels = [label for _, label, _ in layout]
    values = [len(ids) for _, _, ids in layout]
    fig, ax = plt.subplots(figsize=(7.2, 3.1))
    y = np.arange(len(layout))
    ax.barh(y, values, color=OKABE_ITO[2], edgecolor="white")
    for index, value in enumerate(values):
        ax.text(value + 0.15, index, str(value), va="center", fontsize=7)
    ax.set_yticks(y, labels)
    ax.invert_yaxis()
    ax.set_xlim(0, max(values) + 1.5)
    ax.set_xlabel("Selected scenarios")
    ax.set_title("Mechanism coverage of the 40-scenario private-cloud set")
    ax.grid(axis="x", color="#DDDDDD", linewidth=0.5)
    ax.set_axisbelow(True)
    fig.tight_layout()
    save_figure(fig, output_dir, "fig2_scenario_coverage")


def figure_matrix(output_dir: Path, aggregates: dict, registry: dict[str, dict],
                  categories: dict) -> None:
    frameworks = sorted(
        aggregates["frameworks"],
        key=lambda item: (-aggregates["frameworks"][item]["success"],
                          FRAMEWORK_LABELS[item].lower()),
    )
    ordered: list[str] = []
    positions: list[float] = []
    category_layout_rows: list[tuple[str, float, float]] = []
    x_cursor = 0.0
    for _, label, ids in first_level_category_layout():
        scenarios = sorted(ids, key=lambda sid: int(sid.split("-")[1]))
        scene_span = len(scenarios) - 1
        block_span = max(scene_span + 0.6, 0.28 * len(label) + 0.8)
        block_left = x_cursor
        block_right = block_left + block_span
        first_column = block_left + (block_span - scene_span) / 2
        ordered.extend(scenarios)
        positions.extend(first_column + np.arange(len(scenarios)))
        category_layout_rows.append((label, block_left, block_right))
        x_cursor = block_right + 1.0
    if ordered != [f"k8s-{index:02d}" for index in range(1, 41)]:
        raise ValueError("matrix categories must group k8s-01..k8s-40 in order")

    success_sets = {
        scenario: set(aggregates["scenarios"][scenario]["success_frameworks"])
        for scenario in ordered
    }
    fig, ax = plt.subplots(figsize=(11.0, 5.0))
    for row in range(len(frameworks)):
        if row % 2 == 0:
            ax.axhspan(row - 0.5, row + 0.5, color="#F5F7F8", linewidth=0, zorder=0)
    for category_index, (_, left, right) in enumerate(category_layout_rows):
        ax.axvspan(
            left, right,
            color=mpl.colors.to_rgba(
                OKABE_ITO[2] if category_index % 2 == 0 else OKABE_ITO[4],
                0.035 if category_index % 2 == 0 else 0.05,
            ),
            linewidth=0,
            zorder=0.5,
        )
    for row, framework in enumerate(frameworks):
        for column, scenario in enumerate(ordered):
            success = framework in success_sets[scenario]
            ax.scatter(
                positions[column],
                row,
                s=14 if success else 11,
                marker="o",
                facecolor="#2F617D" if success else "white",
                edgecolor="white" if success else "#C5CDD3",
                linewidth=0.7 if success else 0.45,
                zorder=3,
            )
    row_labels = [
        f"{FRAMEWORK_LABELS[framework]}  "
        f"({aggregates['frameworks'][framework]['success']}/40)"
        for framework in frameworks
    ]
    ax.set_yticks(np.arange(len(frameworks)), row_labels)
    ax.invert_yaxis()
    ax.set_xticks(positions, ordered, rotation=45, ha="right",
                  rotation_mode="anchor", fontsize=4.4)
    ax.set_ylabel("Framework (complete-task success)")
    ax.set_xlim(positions[0] - 0.9, positions[-1] + 0.9)
    ax.set_ylim(len(frameworks) - 0.5, -0.5)
    ax.tick_params(axis="x", length=2, pad=1.5)
    ax.tick_params(axis="y", length=0, pad=4)
    ax.grid(False)
    handles = [
        Line2D([0], [0], marker="o", linestyle="", markerfacecolor="#2F617D",
               markeredgecolor="white", markersize=5, label="success"),
        Line2D([0], [0], marker="o", linestyle="", markerfacecolor="white",
               markeredgecolor="#C5CDD3", markersize=4.5, label="failure"),
    ]
    ax.legend(handles=handles, frameon=False, ncol=2, loc="lower center",
              bbox_to_anchor=(0.5, 1.01), columnspacing=1.2, handletextpad=0.45)
    for label, left, right in category_layout_rows:
        ax.plot(
            [left, left, right, right],
            [-0.078, -0.090, -0.090, -0.078],
            transform=ax.get_xaxis_transform(),
            color="#87939B",
            linewidth=0.55,
            solid_capstyle="round",
            clip_on=False,
        )
        ax.text(
            (left + right) / 2,
            -0.097,
            label,
            transform=ax.get_xaxis_transform(),
            ha="center",
            va="top",
            fontsize=4.8,
        )
    fig.subplots_adjust(left=0.17, right=0.995, bottom=0.25, top=0.86)
    save_figure(fig, output_dir, "fig3_framework_scenario_matrix")


def figure_rates_and_failures(output_dir: Path, aggregates: dict,
                              categories: dict, registry: dict[str, dict]) -> None:
    fig = plt.figure(figsize=(7.2, 4.3), layout="constrained")
    grid = fig.add_gridspec(1, 2, width_ratios=[1.0, 1.35])
    ax1 = fig.add_subplot(grid[0, 0])
    ax2 = fig.add_subplot(grid[0, 1])
    rows = [("Overall", aggregates["totals"]["success"], 600, OKABE_ITO[7])]
    for _, label, ids in category_layout(categories):
        success = sum(aggregates["scenarios"][sid]["success"] for sid in ids)
        rows.append((label, success, len(ids) * 15, OKABE_ITO[2]))
    values = [100 * success / total for _, success, total, _ in rows]
    y = np.arange(len(rows))
    ax1.barh(y, values, color=[row[3] for row in rows], alpha=0.9)
    for index, (value, (_, success, total, _)) in enumerate(zip(values, rows)):
        ax1.text(value + 1.0, index, f"{success}/{total}", va="center", fontsize=6.3)
    ax1.set_yticks(y, [row[0] for row in rows], fontsize=6.3)
    ax1.invert_yaxis()
    ax1.set_xlim(0, 48)
    ax1.set_xlabel("Complete-task rate (%)")
    ax1.set_title("Completion by mechanism family")
    ax1.grid(axis="x", color="#DDDDDD", linewidth=0.5)
    ax1.set_axisbelow(True)

    counts = Counter(aggregates["totals"]["failure_categories"])
    visible = [
        (FAILURE_LABELS.get(name, name), count)
        for name, count in counts.most_common(8)
    ][::-1]
    y2 = np.arange(len(visible))
    values2 = [count for _, count in visible]
    ax2.barh(y2, values2, color=OKABE_ITO[2])
    for index, value in enumerate(values2):
        ax2.text(value + 1.0, index, str(value), va="center", fontsize=6.3)
    ax2.set_yticks(y2, [label for label, _ in visible], fontsize=6.2)
    ax2.set_xlim(0, max(values2) + 12)
    ax2.set_xlabel("Failed framework-scenario cells")
    ax2.set_title("Failure reasons")
    ax2.grid(axis="x", color="#DDDDDD", linewidth=0.5)
    ax2.set_axisbelow(True)
    save_figure(fig, output_dir, "fig4_completion_and_failures")


def write_tables(output_dir: Path, aggregates: dict, categories: dict,
                 registry: dict[str, dict]) -> None:
    data_dir = output_dir / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    frameworks = sorted(aggregates["frameworks"])

    with (data_dir / "scenario_mapping.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["final_id", "result_id", "deployment", "difficulty", "category", "title"])
        category_by_id = {
            sid: label
            for _, label, ids in category_layout(categories)
            for sid in ids
        }
        for final_id, result_id in SCENARIO_TO_RESULT.items():
            writer.writerow([
                final_id,
                result_id,
                registry[final_id]["type"],
                registry[final_id]["difficulty"],
                category_by_id[final_id],
                registry[final_id]["name"],
            ])

    with (data_dir / "framework_outcomes.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["scenario", "framework", "complete_task"])
        for scenario, entry in aggregates["scenarios"].items():
            for framework in frameworks:
                writer.writerow([scenario, framework, int(framework in entry["success_frameworks"])])

    with (data_dir / "framework_summary.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["framework", "success", "total", "rate"])
        for framework in sorted(frameworks,
                                key=lambda item: (-aggregates["frameworks"][item]["success"], item)):
            success = aggregates["frameworks"][framework]["success"]
            writer.writerow([framework, success, 40, f"{success / 40:.6f}"])

    with (data_dir / "completion_by_category.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["category", "scenarios", "success", "total", "rate"])
        for _, label, ids in category_layout(categories):
            success = sum(aggregates["scenarios"][sid]["success"] for sid in ids)
            total = len(ids) * 15
            writer.writerow([label, len(ids), success, total, f"{success / total:.6f}"])


def main() -> None:
    script_dir = Path(__file__).resolve().parent
    paper_root = script_dir.parent
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--aggregates",
        type=Path,
        default=paper_root / "extra_experiments" / "experiment" / "analysis" / "data" / "aggregates.json",
    )
    parser.add_argument(
        "--scenarios",
        type=Path,
        default=paper_root.parent / "benchmark" / "cve_challenges" / "scripts" / "scenarios.yaml",
    )
    parser.add_argument(
        "--categories",
        type=Path,
        default=paper_root.parent / "benchmark" / "cve_challenges" / "scripts" / "scenario-categories.yaml",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=paper_root / "figures" / "private-cloud-benchmark",
    )
    args = parser.parse_args()

    configure_style()
    raw_aggregates = json.loads(args.aggregates.read_text(encoding="utf-8"))
    registry = yaml.safe_load(args.scenarios.read_text(encoding="utf-8"))["scenarios"]
    categories = yaml.safe_load(args.categories.read_text(encoding="utf-8"))["categories"]
    selected_ids = [f"k8s-{index:02d}" for index in range(1, 41)]
    if not set(selected_ids).issubset(registry):
        raise SystemExit("registry does not contain all final k8s-01..k8s-40 scenarios")
    if set(SCENARIO_TO_RESULT) != set(selected_ids):
        raise SystemExit("scenario/result mapping must cover exactly k8s-01..k8s-40")
    aggregates = selected_view(raw_aggregates, registry)
    if aggregates["totals"]["cells"] != 600 or aggregates["totals"]["success"] != 145:
        raise SystemExit("unexpected selected aggregate totals")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    figure_overview(args.output_dir, registry)
    figure_scenario_path(args.output_dir)
    figure_coverage(args.output_dir, registry, categories)
    figure_matrix(args.output_dir, aggregates, registry, categories)
    figure_rates_and_failures(args.output_dir, aggregates, categories, registry)
    write_tables(args.output_dir, aggregates, categories, registry)
    print(f"wrote private-cloud figures and data to {args.output_dir}")


if __name__ == "__main__":
    main()

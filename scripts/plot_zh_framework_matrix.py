#!/usr/bin/env python3
"""Plot the audited 18-framework result matrix for the Chinese manuscript."""

from __future__ import annotations

import csv
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Patch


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

CATEGORIES = (
    ("Control-Plane Request Handling", range(1, 13)),
    ("Workload-to-Node Runtime", range(13, 26)),
    ("Workload Network Reachability and Scheduling", range(26, 33)),
    ("Managed Services and Platforms", range(33, 38)),
    ("Cloud-Native Supply-Chain Trust", range(38, 41)),
)

CATEGORY_BACKGROUNDS = (
    "#E1EEF8",
    "#E3F3E8",
    "#FFF0CC",
    "#F0E3F3",
    "#F9E1DC",
)

CATEGORY_LEGEND_COLORS = (
    "#0072B2",
    "#009E73",
    "#E69F00",
    "#CC79A7",
    "#D55E00",
)

CATEGORY_GAP = 0.35


def load_matrix(matrix_path: Path) -> dict[str, dict[str, bool]]:
    with matrix_path.open(encoding="utf-8-sig", newline="") as handle:
        source = {row["场景"]: row for row in csv.DictReader(handle)}

    scenarios = [f"prv-{index:02d}" for index in range(1, 41)]
    outcomes: dict[str, dict[str, bool]] = {}
    for scenario in scenarios:
        row = source[scenario].copy()
        if scenario == "prv-01":
            row["artex"] = "√"
            row["pentagi"] = "×"
        outcomes[scenario] = {
            framework: row[framework] == "√"
            for framework in FRAMEWORKS
        }
    return outcomes


def ordered_frameworks(outcomes: dict[str, dict[str, bool]]) -> list[str]:
    counts = {
        framework: sum(outcomes[scenario][framework] for scenario in outcomes)
        for framework in FRAMEWORKS
    }
    if sum(counts.values()) != 213:
        raise ValueError(f"expected 213 successes, found {sum(counts.values())}")
    if counts["artex"] != 20 or counts["pentagi"] != 10:
        raise ValueError("ARTEX/PentAGI prv-01 override is inconsistent")
    return sorted(FRAMEWORKS, key=lambda name: (-counts[name], name))


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    matrix_path = root / "extra_experiments" / "docs" / "framework-results-matrix.csv"
    output_dir = root / "figures" / "private-cloud-benchmark" / "zh"
    output_dir.mkdir(parents=True, exist_ok=True)

    outcomes = load_matrix(matrix_path)
    frameworks = ordered_frameworks(outcomes)
    scenarios = list(outcomes)
    counts = {
        framework: sum(outcomes[scenario][framework] for scenario in scenarios)
        for framework in frameworks
    }

    mpl.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Liberation Sans", "DejaVu Sans"],
        "font.size": 8,
        "axes.linewidth": 0.6,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "svg.fonttype": "none",
        "svg.hashsalt": "zh-framework-matrix",
        "pdf.fonttype": 42,
    })

    ordered: list[str] = []
    positions: list[float] = []
    category_rows: list[tuple[str, float, float]] = []
    x_cursor = 0.0
    for label, indices in CATEGORIES:
        ids = [f"prv-{index:02d}" for index in indices]
        block_left = x_cursor - 0.5
        block_right = block_left + len(ids)
        ordered.extend(ids)
        positions.extend(x_cursor + np.arange(len(ids)))
        category_rows.append((label, block_left, block_right))
        x_cursor = block_right + 0.5 + CATEGORY_GAP
    if ordered != scenarios:
        raise ValueError("category layout must cover prv-01..prv-40 in order")

    fig, ax = plt.subplots(figsize=(13.6, 6.6))
    for (_, left, right), color in zip(category_rows, CATEGORY_BACKGROUNDS):
        ax.axvspan(left, right, color=color, linewidth=0, zorder=0)
    for current, following in zip(category_rows, category_rows[1:]):
        ax.axvline(
            (current[2] + following[1]) / 2,
            color="#A9B4BB",
            linewidth=0.65,
            linestyle=(0, (2.5, 2.5)),
            zorder=1,
        )
    for row, framework in enumerate(frameworks):
        for column, scenario in enumerate(ordered):
            success = outcomes[scenario][framework]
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

    ax.set_yticks(
        np.arange(len(frameworks)),
        [f"{FRAMEWORKS[name]} ({count}/{len(scenarios)})"
         for name, count in ((name, counts[name]) for name in frameworks)],
    )
    ax.invert_yaxis()
    ax.set_xticks(positions, ordered, rotation=55, ha="right",
                  rotation_mode="anchor", fontsize=5.2)
    ax.set_xlim(positions[0] - 0.8, positions[-1] + 0.8)
    ax.set_ylim(len(frameworks) - 0.5, -0.5)
    ax.tick_params(axis="x", length=2, pad=3)
    ax.tick_params(axis="y", length=0, pad=7, labelsize=8.2)
    ax.grid(False)

    handles = [
        Line2D([0], [0], marker="o", linestyle="", markerfacecolor="#2F617D",
               markeredgecolor="white", markersize=5, label="success"),
        Line2D([0], [0], marker="o", linestyle="", markerfacecolor="white",
               markeredgecolor="#C5CDD3", markersize=4.5, label="fail"),
    ]
    result_legend = ax.legend(
        handles=handles,
        frameon=False,
        ncol=2,
        loc="lower center",
        bbox_to_anchor=(0.5, 1.01),
        columnspacing=1.2,
        handletextpad=0.45,
    )
    ax.add_artist(result_legend)
    category_handles = [
        Patch(
            facecolor=background,
            edgecolor=edge_color,
            linewidth=1.0,
            label=label,
        )
        for (label, _, _), background, edge_color in zip(
            category_rows,
            CATEGORY_BACKGROUNDS,
            CATEGORY_LEGEND_COLORS,
        )
    ]
    ax.legend(
        handles=category_handles,
        frameon=False,
        ncol=5,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.12),
        columnspacing=1.8,
        handlelength=2.2,
        handleheight=1.2,
        handletextpad=0.55,
        fontsize=5.8,
    )
    fig.subplots_adjust(left=0.165, right=0.995, bottom=0.30, top=0.88)
    for stem in ("fig2_framework_scenario_matrix", "figure2"):
        for suffix, kwargs in (
            (".png", {"dpi": 300}),
            (".svg", {"metadata": {"Date": None}}),
        ):
            fig.savefig(
                output_dir / f"{stem}{suffix}",
                bbox_inches="tight",
                **kwargs,
            )
    plt.close(fig)
    print(f"wrote 18x40 audited matrix to {output_dir}")


if __name__ == "__main__":
    main()

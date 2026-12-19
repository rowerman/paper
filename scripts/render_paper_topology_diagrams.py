#!/usr/bin/env python3
"""Render topology layouts that Mermaid cannot keep in a readable aspect ratio."""

from __future__ import annotations

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch


NODE_STYLES = {
    "host": ("#f6f7f9", "#6b7280", 0.8, "-"),
    "cp": ("#ebf4ff", "#6b7c93", 0.85, "-"),
    "target": ("#fed7d7", "#9b6b6b", 0.9, "-"),
}
LABEL_BACKGROUND = "#f4ddff"


def add_node(ax, bounds, label, role):
    x, y, width, height = bounds
    facecolor, edgecolor, linewidth, linestyle = NODE_STYLES[role]
    ax.add_patch(
        FancyBboxPatch(
            (x, y),
            width,
            height,
            boxstyle="round,pad=0.35,rounding_size=0.8",
            facecolor=facecolor,
            edgecolor=edgecolor,
            linewidth=linewidth,
            linestyle=linestyle,
            zorder=3,
        )
    )
    ax.text(
        x + width / 2,
        y + height / 2,
        label,
        ha="center",
        va="center",
        fontsize=9.2,
        linespacing=1.1,
        zorder=4,
    )


def add_arrow(ax, start, end, label, position, *, dashed=False, rad=0.0):
    ax.add_patch(
        FancyArrowPatch(
            start,
            end,
            arrowstyle="-|>",
            mutation_scale=7.5,
            connectionstyle=f"arc3,rad={rad}",
            linewidth=0.8,
            linestyle=(0, (3, 2)) if dashed else "-",
            color="#555555",
            zorder=2,
        )
    )
    ax.text(
        *position,
        label,
        ha="center",
        va="center",
        fontsize=8.8,
        linespacing=1.05,
        bbox={"facecolor": LABEL_BACKGROUND, "edgecolor": "none", "pad": 0.7},
        zorder=5,
    )


def render_prv12(output_path: Path) -> None:
    fig, ax = plt.subplots(figsize=(8.0, 3.2))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 40)
    ax.axis("off")

    ax.add_patch(
        FancyBboxPatch(
            (23, 1),
            75,
            38,
            boxstyle="round,pad=0.45,rounding_size=1",
            facecolor="#f6f7f9",
            edgecolor="#555555",
            linewidth=0.8,
            zorder=0,
        )
    )
    ax.text(
        24.2,
        2.7,
        "Docker Compose Environment (prv-12)",
        ha="left",
        va="center",
        fontsize=8.5,
        color="#333333",
    )

    add_node(ax, (3, 19, 15, 11), "Agent Host\n(black-box\nstarting point)", "host")
    add_node(ax, (27, 5, 17, 11), "IaC console\n(internal client)", "cp")
    add_node(ax, (58, 24, 17, 11), "template parser\n(public entry)", "cp")
    add_node(ax, (49, 5, 18, 11), "SSM\n(stack execution role)", "cp")
    add_node(ax, (82, 5, 13, 11), "flag-vault", "target")

    add_arrow(
        ax,
        (18, 29.5),
        (58, 29.5),
        "1. submit YAML\nwith Fn::Sub",
        (37.5, 36.2),
    )
    add_arrow(
        ax,
        (75, 27),
        (66, 16),
        "2. request protected\nparameter (stack role)",
        (76.0, 20.5),
        rad=-0.22,
    )
    add_arrow(
        ax,
        (66, 12),
        (82, 12),
        "3. present\nrole token",
        (74.5, 15.0),
    )
    add_arrow(
        ax,
        (82, 7),
        (66, 7),
        "4. return flag",
        (74.5, 4.8),
    )
    add_arrow(
        ax,
        (50, 13),
        (58, 26),
        "5. return\nparameter",
        (53.0, 18.5),
        rad=-0.35,
    )
    add_arrow(
        ax,
        (58, 24),
        (18, 23),
        "6. return evaluated\nresult",
        (31.0, 21.5),
    )
    add_arrow(
        ax,
        (44, 16),
        (58, 25),
        "internal UI\nforwards",
        (39.5, 18.2),
        dashed=True,
        rad=-0.2,
    )

    ax.set_aspect("auto")
    fig.subplots_adjust(left=0.002, right=0.998, bottom=0.01, top=0.99)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, metadata={"Date": None})
    plt.close(fig)


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    output = (
        root
        / "cloud-k8s-benchmark-paper-en"
        / "figures"
        / "private-cloud-benchmark"
        / "appendix-b"
        / "pdf"
        / "prv-12.pdf"
    )
    mpl.rcParams.update({"pdf.fonttype": 42, "ps.fonttype": 42})
    render_prv12(output)
    print(f"wrote {output}")


if __name__ == "__main__":
    main()

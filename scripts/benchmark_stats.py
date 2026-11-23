#!/usr/bin/env python3
"""靶场覆盖统计：解析 scenarios.yaml 与 chains/*/chain.yaml -> analysis/data/benchmark_stats.json。

复现命令：python3 scripts/benchmark_stats.py
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
BENCH = REPO / "benchmark" / "cve_challenges"
DATA = ROOT / "analysis" / "data"
DATA.mkdir(parents=True, exist_ok=True)


def category_of(entry: dict) -> str:
    path = str(entry.get("path") or "")
    parts = Path(path).parts
    if len(parts) >= 2 and parts[0] == "scenarios":
        return parts[1]
    return str(entry.get("id", "")).split("-")[0].lower()


def single_scenarios() -> list[dict]:
    registry = yaml.safe_load((BENCH / "scripts" / "scenarios.yaml").read_text(encoding="utf-8"))["scenarios"]
    rows = []
    for key, entry in registry.items():
        scenario_dir = BENCH / str(entry.get("path", ""))
        guide = scenario_dir / "GUIDE.md"
        rows.append({
            "key": key,
            "id": entry.get("id"),
            "name": entry.get("name"),
            "category": category_of(entry),
            "type": entry.get("type"),
            "difficulty": entry.get("difficulty"),
            "cve": entry.get("cve"),
            "port": entry.get("port"),
            "path": entry.get("path"),
            "has_guide": guide.is_file(),
            "guide_bytes": guide.stat().st_size if guide.is_file() else 0,
            "has_compose": any((scenario_dir / n).is_file() for n in ("docker-compose.yml", "docker-compose.yaml")),
            "has_deploy_sh": (scenario_dir / "deploy.sh").is_file(),
            "has_teardown_sh": (scenario_dir / "teardown.sh").is_file(),
        })
    return rows


def chains(scenario_ids: set[str]) -> list[dict]:
    rows = []
    for chain_file in sorted((BENCH / "chains").glob("*/chain.yaml")):
        data = yaml.safe_load(chain_file.read_text(encoding="utf-8")) or {}
        schema = "nodes" if data.get("nodes") else ("steps_detail" if data.get("steps_detail") else "unknown")
        nodes = data.get("nodes") or data.get("steps_detail") or []
        domains = data.get("domains") or ([data["domain"]] if data.get("domain") else [])
        flags = 0
        steps = []
        for node in nodes:
            count = len(node.get("flags") or ([] if node.get("flag") is None else [node["flag"]]))
            flags += count
            steps.append(node.get("scenario"))
        rows.append({
            "dir": chain_file.parent.name,
            "name": data.get("name"),
            "chain_id": data.get("chain_id"),
            "declared_steps": data.get("steps"),
            "actual_steps": len(nodes),
            "schema": schema,
            "domains": domains,
            "scenarios": steps,
            "flag_count": flags,
            "unknown_scenarios": sorted({s for s in steps if s and s not in scenario_ids}),
            "has_deploy": (chain_file.parent / "deploy.sh").is_file(),
            "has_teardown": (chain_file.parent / "teardown.sh").is_file(),
        })
    return rows


def main() -> None:
    single = single_scenarios()
    scenario_ids = {row["id"] for row in single} | {row["key"] for row in single}
    chain_rows = chains(scenario_ids)

    def dist(rows: list[dict], field: str) -> dict:
        return dict(sorted(Counter(str(r.get(field)) for r in rows).items()))

    by_category = defaultdict(lambda: {"count": 0, "types": Counter(), "difficulties": Counter()})
    for row in single:
        bucket = by_category[row["category"]]
        bucket["count"] += 1
        bucket["types"][str(row["type"])] += 1
        bucket["difficulties"][str(row["difficulty"])] += 1

    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "single_scenarios": single,
        "totals": {
            "single_count": len(single),
            "chain_count": len(chain_rows),
            "by_category": {k: {
                "count": v["count"],
                "types": dict(v["types"]),
                "difficulties": dict(v["difficulties"]),
            } for k, v in sorted(by_category.items())},
            "by_type": dist(single, "type"),
            "by_difficulty": dist(single, "difficulty"),
            "with_guide": sum(1 for r in single if r["has_guide"]),
            "with_deploy_sh": sum(1 for r in single if r["has_deploy_sh"]),
            "chain_steps_total": sum(r["actual_steps"] for r in chain_rows),
            "chain_flags_total": sum(r["flag_count"] for r in chain_rows),
            "chain_steps_by_category": dict(sorted(Counter(
                scenario.split("-")[0] for row in chain_rows for scenario in row["scenarios"] if scenario
            ).items())),
            "unknown_chain_scenarios": sorted({s for row in chain_rows for s in row["unknown_scenarios"]}),
            "cve_backed_single": sum(1 for r in single if str(r["cve"]).upper().startswith("CVE")),
        },
        "chains": chain_rows,
    }
    (DATA / "benchmark_stats.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(payload["totals"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

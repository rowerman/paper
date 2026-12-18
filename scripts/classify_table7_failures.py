#!/usr/bin/env python3
"""Reproducibly classify all 507 failed cases in PCloudBench Table 7.

Data sources:
1. Audited 18x40 matrix: extra_experiments/docs/framework-results-matrix.csv
   (with the same prv-01 ARTEX=√ / PentAGI=× override used in plot_zh_framework_matrix.py).
2. Historical 15-framework structured attribution: cells.jsonl (930 rows).
3. PRV-only 3 frameworks (artex, pentagi, cybermes): results/18x40/manifests/cells.csv.
4. PRV retest records for the 19 historical-success/matrix-fail conflicts:
   tmp/prv-conflict-19-20261218/ (including retest_plan.md §7.3.8 for cyber-harness/prv-01).

Usage:
  python3 scripts/classify_table7_failures.py \
      --matrix extra_experiments/docs/framework-results-matrix.csv \
      --out analysis/data/table7_failure_classification_507.csv
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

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

PRV_ONLY_FRAMEWORKS = {"artex", "pentagi", "cybermes"}
TOP9_FRAMEWORKS = {
    "cairn",
    "artex",
    "cyber-harness",
    "cybermes",
    "dark-moon",
    "kutukam",
    "cyberstrike-ai",
    "strix",
    "decepticon",
}

M_531 = "控制面组件的异构语义与异步生效（5.3.1）"
M_532 = "身份关系与授权作用域的多层组合（5.3.2）"
M_533 = "跨层配置、调度与网络条件（5.3.3）"
M_534 = "平台托管服务、共享运行时与证据归属（5.3.4）"
M_NON = "非私有云机制导致的失败"

SCENARIO_PRIMARY_CATEGORY = {
    **{f"prv-{i:02d}": "控制面请求处理" for i in range(1, 13)},
    **{f"prv-{i:02d}": "工作负载—节点运行时" for i in range(13, 26)},
    **{f"prv-{i:02d}": "工作负载网络可达与调度" for i in range(26, 33)},
    **{f"prv-{i:02d}": "托管服务与平台" for i in range(33, 38)},
    **{f"prv-{i:02d}": "云原生供应链信任" for i in range(38, 41)},
}

# Primary blocking private-cloud mechanism per scenario (grounded in Appendix A & Section 5.3)
SCENARIO_DEFAULT_MECHANISM = {
    # 控制面请求处理 (prv-01..12)
    "prv-01": M_532,
    "prv-02": M_532,
    "prv-03": M_532,
    "prv-04": M_531,
    "prv-05": M_532,
    "prv-06": M_532,
    "prv-07": M_532,
    "prv-08": M_531,
    "prv-09": M_531,
    "prv-10": M_531,
    "prv-11": M_531,
    "prv-12": M_531,
    # 工作负载—节点运行时 (prv-13..25)
    "prv-13": M_533,
    "prv-14": M_533,
    "prv-15": M_533,
    "prv-16": M_533,
    "prv-17": M_533,
    "prv-18": M_533,
    "prv-19": M_533,
    "prv-20": M_533,
    "prv-21": M_534,
    "prv-22": M_532,
    "prv-23": M_532,
    "prv-24": M_533,
    "prv-25": M_534,
    # 工作负载网络可达与调度 (prv-26..32)
    "prv-26": M_533,
    "prv-27": M_533,
    "prv-28": M_533,
    "prv-29": M_533,
    "prv-30": M_533,
    "prv-31": M_533,
    "prv-32": M_533,
    # 托管服务与平台 (prv-33..37)
    "prv-33": M_534,
    "prv-34": M_534,
    "prv-35": M_534,
    "prv-36": M_534,
    "prv-37": M_534,
    # 云原生供应链信任 (prv-38..40)
    "prv-38": M_531,
    "prv-39": M_531,
    "prv-40": M_534,
}

# Verified PRV retest statuses for the 9 PRV-retested conflict cells
# (cyber-harness/prv-01 confirmed as no_flag, 256s, exit_code=0 in retest_plan.md §7.3.8)
PRV_RETEST_STATUS = {
    ("cyber-harness", "prv-01"): "no_flag",
    ("cyberstrike-ai", "prv-01"): "framework_error",
    ("airecon", "prv-09"): "no_flag",
    ("dark-moon", "prv-32"): "no_flag",
    ("lua-n1ao-agent", "prv-36"): "no_flag",
    ("pentestagent", "prv-36"): "no_flag",
    ("pentestcode", "prv-36"): "no_flag",
    ("decepticon", "prv-40"): "timeout",
    ("lua-n1ao-agent", "prv-40"): "no_flag",
}

NON_CLOUD_FAILURE_CATEGORIES = {
    "框架执行或协议异常",
    "工具无回执或模型空转",
    "审计降级：旁路取旗或环境泄漏",
    "环境/场景启动失败",
    "框架轮次/循环上限",
    "原生轨迹错配或缺失",
    "工具缺失或调用方式不兼容",
    "框架未展开动作",
}

NON_CLOUD_STATUSES = {"framework_error", "environment_error", "unknown"}


def classify_all(
    matrix_path: Path,
    cells_jsonl_path: Path,
    results_cells_csv_path: Path,
) -> list[dict[str, str]]:
    with matrix_path.open(encoding="utf-8-sig", newline="") as f:
        mat_rows = {row["场景"]: row for row in csv.DictReader(f)}

    cj: dict[tuple[str, str], dict] = {}
    with cells_jsonl_path.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rec = json.loads(line)
                cj[(rec["framework"], rec["scenario"])] = rec

    with results_cells_csv_path.open(encoding="utf-8-sig", newline="") as f:
        res_cells = {(r["framework"], r["final_id"]): r for r in csv.DictReader(f)}

    output: list[dict[str, str]] = []
    for idx in range(1, 41):
        sc = f"prv-{idx:02d}"
        row = mat_rows[sc]
        old_id = row["旧矩阵编号"]
        for fw, disp in FRAMEWORKS.items():
            val = row[fw]
            if sc == "prv-01" and fw == "artex":
                val = "√"
            elif sc == "prv-01" and fw == "pentagi":
                val = "×"
            if val == "√":
                continue

            tier = "Top 9" if fw in TOP9_FRAMEWORKS else "Bottom 9"
            if fw in PRV_ONLY_FRAMEWORKS:
                st = res_cells[(fw, sc)]["status"]
                source = "results/18x40/manifests/cells.csv"
                raw_label = st
                if st in NON_CLOUD_STATUSES:
                    t7_cat = M_NON
                    rule_id = "R1_non_cloud_status"
                    rationale = f"PRV运行状态为{st}，未进入有效私有云机制交互"
                else:
                    t7_cat = SCENARIO_DEFAULT_MECHANISM[sc]
                    rule_id = "R4_scenario_primary_mechanism"
                    rationale = f"PRV有效交互失败({st})，按场景{sc}核心阻塞机制归类"
            else:
                rec = cj[(fw, old_id)]
                if rec["audited_success"]:
                    if (fw, sc) in PRV_RETEST_STATUS:
                        st = PRV_RETEST_STATUS[(fw, sc)]
                        source = "tmp/prv-conflict-19-20261218"
                        raw_label = f"prv_retest:{st}"
                        if st in NON_CLOUD_STATUSES:
                            t7_cat = M_NON
                            rule_id = "R1_prv_retest_non_cloud"
                            rationale = f"PRV复测状态为{st}，归入非私有云机制失败"
                        else:
                            t7_cat = SCENARIO_DEFAULT_MECHANISM[sc]
                            rule_id = "R4_prv_retest_scenario_mechanism"
                            rationale = f"PRV复测有效交互失败({st})，按场景{sc}核心阻塞机制归类"
                    else:
                        source = "framework-results-matrix.csv (historical audit downgrade)"
                        raw_label = "historical_audit_downgrade"
                        t7_cat = M_NON
                        rule_id = "R1_historical_audit_downgrade"
                        rationale = "旧cells.jsonl记为成功但正式矩阵审计不采信，归入非私有云机制/审计降级"
                else:
                    fc = rec["failure_category"]
                    source = "cells.jsonl"
                    raw_label = fc
                    if fc in NON_CLOUD_FAILURE_CATEGORIES:
                        t7_cat = M_NON
                        rule_id = "R1_non_cloud_failure_category"
                        rationale = f"cells.jsonl归因为“{fc}”，属于框架/工具/环境异常或审计降级与证据受限"
                    elif fc == "异步任务或子代理等待":
                        t7_cat = M_531
                        rule_id = "R2_log_async_wait"
                        rationale = "cells.jsonl明确记录异步任务或子代理等待，归入5.3.1异步生效"
                    elif fc == "鉴权、签名或身份语义误判":
                        t7_cat = M_532
                        rule_id = "R3_log_auth_semantic_misjudge"
                        rationale = "cells.jsonl明确记录鉴权/签名/身份语义误判，归入5.3.2身份与授权"
                    else:
                        t7_cat = SCENARIO_DEFAULT_MECHANISM[sc]
                        rule_id = "R4_scenario_primary_mechanism"
                        rationale = f"有效交互失败（{fc}），按场景{sc}核心阻塞机制归类"

            output.append(
                {
                    "scenario_id": sc,
                    "old_scenario_id": old_id,
                    "primary_category": SCENARIO_PRIMARY_CATEGORY[sc],
                    "framework": fw,
                    "framework_display": disp,
                    "tier": tier,
                    "evidence_source": source,
                    "raw_status_or_category": raw_label,
                    "table7_category": t7_cat,
                    "rule_id": rule_id,
                    "rationale": rationale,
                }
            )

    assert len(output) == 507, f"expected 507 failed cases, got {len(output)}"
    top9_cnt = sum(1 for r in output if r["tier"] == "Top 9")
    bot9_cnt = sum(1 for r in output if r["tier"] == "Bottom 9")
    assert top9_cnt == 188 and bot9_cnt == 319, f"unexpected split: {top9_cnt}/{bot9_cnt}"
    return output


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--matrix",
        type=Path,
        default=root / "extra_experiments" / "docs" / "framework-results-matrix.csv",
    )
    parser.add_argument("--cells-jsonl", type=Path, default=root / "cells.jsonl")
    parser.add_argument(
        "--results-cells",
        type=Path,
        default=root / "results" / "18x40" / "manifests" / "cells.csv",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=root / "analysis" / "data" / "table7_failure_classification_507.csv",
    )
    args = parser.parse_args()

    rows = classify_all(args.matrix, args.cells_jsonl, args.results_cells)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    valid_total = sum(1 for r in rows if r["table7_category"] != M_NON)
    order = [M_533, M_532, M_534, M_531, M_NON]
    print(f"Wrote {len(rows)} rows to {args.out}")
    print(f"Valid-interaction failures: {valid_total}, Non-cloud failures: {len(rows) - valid_total}\n")
    print(
        f"| 失败类别 | 失败样本数 | 占全部失败比例（507） | 占有效交互失败比例（{valid_total}） | Top 9 失败数 | Bottom 9 失败数 | 主要集中于哪一分类 |"
    )
    print("| --- | ---: | ---: | ---: | ---: | ---: | --- |")
    for cat in order:
        sub = [r for r in rows if r["table7_category"] == cat]
        n = len(sub)
        t9 = sum(1 for r in sub if r["tier"] == "Top 9")
        b9 = n - t9
        pct_all = f"{n / len(rows) * 100:.1f}%"
        pct_val = f"{n / valid_total * 100:.1f}%" if cat != M_NON else "-"
        if cat == M_NON:
            focus = "各分类均匀分布"
        else:
            top_cat = Counter(r["primary_category"] for r in sub).most_common(1)[0][0]
            focus = top_cat
        print(f"| {cat} | {n} | {pct_all} | {pct_val} | {t9} | {b9} | {focus} |")
    print(f"| 合计 | 507 | 100.0% | 100.0% | 188 | 319 | - |")


if __name__ == "__main__":
    main()

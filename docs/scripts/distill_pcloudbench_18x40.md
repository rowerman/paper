# distill_pcloudbench_18x40.py

## 职责

把 `results/18x40` 的详细证据转换为适合 GitHub 上传和失败模式分析的轻量版本。
输出每格的工具调用索引、可见推理、最终报告、任务和状态元数据。

## 数据来源

- `results/18x40`：当前标准化结果目录。
- `extra_experiments/experiment/analysis/data/cells.jsonl`：15 个框架的归一化动作与决策。
- `figures/private-cloud-benchmark/data/scenario_mapping.csv`：最终编号与旧结果编号映射。

## 输出

- `tool-calls.jsonl`：工具名、时间、阶段、简短说明、状态和重复次数。
- `reasoning.md`：原始轨迹中可见的规划和决策文本。
- `reports/`：净化后的 Markdown/SARIF 报告。
- `cell.json`：状态、耗时、flag 数量和提取边界。
- `task.txt`：净化后的任务说明。

不输出完整命令参数、原始工具正文、流式增量或 API 请求载荷。动态 flag、JWT、
Bearer token、私钥和 kubeconfig 材料会脱敏。

## 使用

```bash
python3 scripts/distill_pcloudbench_18x40.py --dry-run
python3 scripts/distill_pcloudbench_18x40.py --output results/18x40-analysis --export
python3 scripts/distill_pcloudbench_18x40.py --verify
```

## 修改注意

- 不得把命令参数或工具输出重新加入 `tool-calls.jsonl`。
- 新增提取器时必须保留提取边界，不能在缺失数据时编造动作。
- 报告和推理写入前必须经过脱敏。
- `tool-call description` 只描述工具、阶段和操作类别。

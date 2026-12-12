# PCloudBench 18x40 分析版

本包包含 18 个框架与 `prv-01..prv-40` 共 720 个结果。

每格保留：

- `tool-calls.jsonl`：工具名、时间、阶段、简短说明、状态和重复次数。
- `reasoning.md`：原始轨迹中可见的规划和决策文本。
- `reports/`：净化后的最终 Markdown/SARIF 报告。
- `cell.json`：状态、耗时和 flag 命中数量。
- `task.txt`：净化后的任务说明。

不包含完整命令参数、原始工具输出、流式增量、API 请求正文或原始会话日志。
动态 flag、令牌和常见凭据已脱敏。

共提取 28540 条工具调用和
26672 条可见推理/决策。

其中 57 个格子因原始证据只保存状态或没有
可解析轨迹，`tool-calls.jsonl` 为空，具体边界写在对应 `cell.json`。

`tool-calls.jsonl` 中的 `description` 是归一化后的工具选择说明，不包含
原始命令参数或工具输出正文。

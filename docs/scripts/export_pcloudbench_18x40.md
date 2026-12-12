# export_pcloudbench_18x40.py

## 职责

从 `extra_experiments/experiment/framework-runs` 抽取论文使用的 18 个框架与
`prv-01..prv-40` 共 720 个结果。每格优先使用最终编号目录，缺失时回退到旧结果编号，
并选择编号最小的 attempt。

## 被谁调用

人工执行数据导出、复现和验收时调用；不参与 benchmark 或框架运行流程。

## 调用谁

- `figures/private-cloud-benchmark/data/scenario_mapping.csv`：最终编号与旧结果编号映射。
- `extra_experiments/experiment/framework-runs`：原始 attempt 证据。

## 输出

默认写出 `results/18x40`，包括标准化后的 720 个 attempt 目录，以及逐格来源、
文件校验和、符号链接、精简项和包级统计清单。SQLite/DB 状态文件、WAL/SHM
和 `images-before/after-adapter.txt` 不进入结果包。网络抓包、提取后的运行镜像、
工具 snapshot、静态代理提示词和 Codex 技能文档也按框架路径排除。

## 使用

```bash
python3 scripts/export_pcloudbench_18x40.py --dry-run
python3 scripts/export_pcloudbench_18x40.py --export
python3 scripts/export_pcloudbench_18x40.py --verify
```

`--export` 默认拒绝覆盖已有输出。导出包包含动态 flag、凭据和内部地址，只能保存在
仅当前用户可访问的位置。

## 修改注意

- 不得把 `attempt-2` 与 `attempt-1` 拼成虚假的多轮结果。
- 新增精简规则时要同时保留来源路径和原因，不能静默丢文件。
- 已保留但内容完全相同的文件使用包内硬链接去重，不能链接回原始证据树。
- SQLite/DB 状态文件不作为分析证据导出；如未来需要恢复，使用
  `excluded-files.csv` 中的源路径回原证据树查找。

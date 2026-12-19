# plot_zh_framework_matrix.py

## 负责功能

从 `extra_experiments/docs/framework-results-matrix.csv` 读取 18 个框架在 40 个场景上的结果，按最终成功数排序，并生成论文使用的框架-场景结果矩阵图。

## 调用关系

- 由开发者直接运行，不被其他项目模块导入。
- 读取 `extra_experiments/docs/framework-results-matrix.csv`。
- 写入 `figures/private-cloud-benchmark/zh/` 下的 `fig2_framework_scenario_matrix.*` 和 `figure2.*`。
- 写入 `cloud-k8s-benchmark-paper-en/figures/private-cloud-benchmark/fig2_framework_scenario_matrix_portrait.pdf`，供英文投稿版使用。

## 修改注意

- `prv-01` 的 ARTEX/PentAGI 结果包含人工审计覆盖，修改原始 CSV 后需同步检查该覆盖是否仍然成立。
- 当前审计口径要求矩阵总成功数为 213，ARTEX 为 20，PentAGI 为 10；脚本会主动校验这些约束。
- 分类区间必须连续覆盖 `prv-01` 到 `prv-40`，否则脚本会报错。
- 投稿版使用黑白可区分的实心/空心点和独立成功数柱，不能用浅色作为唯一区分方式。

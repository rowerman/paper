# SecureComm 论文排版

## 入口与构建

- 在 `securitycomm/` 中编译 `main.tex`，生成该目录下的 `main.pdf`。
- 对外交付文件 `PCloudBench-SecureComm.pdf` 是该 PDF 的副本。
- 论文使用未经改写的 `llncs.cls`，入口通过 `a4paper` 选项把输出设为 A4。不要通过修改类文件、其他纸张设置或强制边距来改变官方 12.2 × 19.3 cm 版心。

## 交叉引用

- 子节引用使用语义名称和标签，不写死章节号码，也不显示 LNCS 不编号的子节号。
- Table 7 的分类名直接链接到对应机制分析；Appendix A 的说明链接到 `sec:framework-analysis`。
- 新增或移动标题时保留标签，并检查编译日志中没有未解析引用。

## 表格与浮动体

- 小版心中的表格优先明确分配列宽，并在含义明确处主动换行；不要依赖 LaTeX 拆词。
- 框架名与引用号保持在同一文本块，`PCloudBench` 使用 `\PCloudBench` 防止跨行断开。
- Section 5.1 的结果矩阵使用竖向 `figure[H]`，放在引导说明之后，图幅宽度
  等于正文版心宽度。图注说明成功与失败标记、最终计数以及 C1–C5 的场景
  范围；不要改回顶部浮动体或重新裁剪原图。
- Table 5、Table 6 和 Fig. 2 均使用 `[H]` 维持阅读顺序，避免顶部浮动体
  越过 Section 5 标题或 Fig. 2。修改这些图表位置时需要重新检查标题页首
  位置和相邻图表顺序。

## Alt Text 与灰度

- 当前官方 `llncs.cls` 与 LaTeX 自动 tagging 的 `proof` 环境冲突，不能直接打开
  `DocumentMetadata` tagging。投稿系统的图表 Alt Text 字段需要单独填写。
- Fig. 1 和 Fig. 2 的源码保留 `\includegraphics` 的 `alt` 描述；修改图片含义时
  同步更新，但不要把源码中的 `alt` 当作已生成的 PDF 标签。
- Fig. 2 用实心圆表示成功、空心圆表示失败，并保留 C1–C5 分隔线；修改配色后
  必须重新做灰度预览，不能只依赖蓝色和浅灰色的色差。
- Fig. 1 的白边裁剪只在使用处设置，不能修改共享原图。

## 附录

- Appendix A 使用 `\scenarioentry` 输出每条场景。修改场景数据时仍按七个字段传入，不要只改生成的 PDF。
- Appendix B 使用 `\topologydiagram` 测量每张图的实际尺寸后决定分页。不要改成固定每页图数，也不要重新放回窄列 `longtable`。
- 拓扑图保持完整版心宽度；增加图片后需要重新检查是否出现只剩标题、空白页或跨页图组。
- 图路径和面向读者的说明不得暴露包含 `zh` 的内部目录。

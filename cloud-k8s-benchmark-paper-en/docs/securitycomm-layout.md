# SecureComm 论文排版

## 入口与构建

- 在 `securitycomm/` 中编译 `main.tex`，生成该目录下的 `main.pdf`；这是当前
  默认交付文件。
- `main_big.pdf` 是使用放大版图片生成的 64 页并行版本，与 `main.pdf` 一并保留。
- `main.tex` 直接引用默认版 `prv-XX.pdf`；对应的 `prv-XX_big.pdf` 不得覆盖
  默认图，除非目的就是重新生成放大版。
- 论文使用未经改写的 `llncs.cls`，入口通过 `a4paper` 选项把输出设为 A4。不要通过修改类文件、其他纸张设置或强制边距来改变官方 12.2 × 19.3 cm 版心。

## 交叉引用

- 子节引用使用语义名称和标签，不写死章节号码，也不显示 LNCS 不编号的子节号。
- Table 2、Table 3 和 Appendix A 的 Table 8 必须在正文中通过标签直接引用。
- Table 7 的分类名直接链接到对应机制分析；Appendix A 的说明链接到 `sec:framework-analysis`。
- 新增或移动标题时保留标签，并检查编译日志中没有未解析引用。

## 参考文献

- 参考文献中需要保留大小写的名称使用嵌套花括号，例如 `{GitHub}` 和
  `{{Dark-Moon}}`，避免 `splncs04.bst` 改写大小写。
- LLM 复合词只保护缩写本身，写作 `{LLM}-driven`、`{LLM}-based`、
  `{LLM}-generated` 和 `{LLM}-orchestrated`，保持 sentence case。
- URL 使用 `xurl`，但协议、域名和完整 DOI 仍包装为不可断行单元。`xurl` 只
  用于让普通长路径中的连续字母或提交哈希可以安全换行；不要移除前缀保护。
- GitHub `@misc` 的标题与 URL 之间通过 `\biburlsep` 增加视觉间距；该分隔在
  URL 换行时不得形成行首缩进。参考文献分组的局部基线伸缩为 0.925，不得把
  这一设置扩大到正文；调整间距后必须重新确认 References 仍为第 19–21 页。

## 表格与浮动体

- 小版心中的表格优先明确分配列宽，并在含义明确处主动换行；不要依赖 LaTeX 拆词。
- 框架名与引用号保持在同一文本块，`PCloudBench` 使用 `\PCloudBench` 防止跨行断开。
- Table 3 使用 `0.52\textwidth` 机制列、`0.14\textwidth` 计数列和剩余 `X`
  场景 ID 列；不要把固定列宽重新压回不足一个版心。
- Table 7 首列使用 `0.29\textwidth`，失败数列使用 `0.060\textwidth`，其余
  数字列保持表头和数值单行显示；四个机制名称的超链接内保留动态小节引用。
- Table 4 使用底部或独立页浮动。其前一段必须整体分页，避免表格插在段落中
  后只剩两行孤立文本。
- Section 5.1 先排版章节标题、小节标题和图表引导文字，再放置 Table 5 与
  `figure[!bp]` 的结果矩阵。禁止顶部浮动是为了防止图表跑到章节标题之前，
  不要改用 `[H]`，也不要重新裁剪原图。图注说明成功与失败标记、最终计数以及
  C1–C5 的场景范围。

## Alt Text 与灰度

- SecureComm 当前规则要求图和表具有描述性文字，并未要求 PDF/UA 标签树。
  当前官方 `llncs.cls` 与 LaTeX 自动 tagging 的 `proof` 环境冲突，不能直接打开
  `DocumentMetadata` tagging。源码中的 `alt` 不作为已生成的 PDF 标签。
- Fig. 1 和 Fig. 2 的源码保留 `\includegraphics` 的 `alt` 描述；修改图片含义时
  同步更新，但不要把源码中的 `alt` 当作已生成的 PDF 标签。
- 图表的可见题注或紧邻正文必须能独立说明内容。`securitycomm/alt-text.md`
  按最终编号提供可复制到投稿系统的描述；调整图号或图表内容时同步更新。
- Fig. 2 用实心圆表示成功、空心圆表示失败，并保留 C1–C5 分隔线；修改配色后
  必须重新做灰度预览，不能只依赖蓝色和浅灰色的色差。
- Fig. 2 横轴按五个类别从左到右依次排列 `prv-01` 至 `prv-40`，题注必须明确
  说明这一顺序；重绘图片不显示各列底部的场景 ID。
- Fig. 1 的白边裁剪只在使用处设置，不能修改共享原图。

## 附录

- Appendix A 使用 `\scenarioentry` 输出每条场景。修改场景数据时仍按七个字段传入，不要只改生成的 PDF。
- Appendix B 仅展示 Table 8 中标有 `\textdagger{}` 的 10 个零解场景。其余 30 个场景只指向匿名补充仓库，不得写入 URL 或真实账号名。
- Appendix B 使用 `\topologydiagram` 测量每张图的实际尺寸后决定分页，并保留 `\refstepcounter{figure}` 与 `alt` 属性。首个可选参数是高度上限，默认 `0.80\textheight`，`prv-03` 使用 `0.64\textheight` 以避免标题页近乎空白，并容纳新增图注。每个调用同时提供可见的流程说明和同文 `alt` 描述。不要改成固定每页图数，也不要重新放回窄列 `longtable`。
- 横向附录页声明 `\pagestyle{plain}`，但 `pdflscape` 会把普通页脚旋成侧面竖排
  数字，因此该环境内清空常规页脚，并用 `shipout/foreground` 在旋转后的页面
  底部居中画出页码。退出 `landscape` 后恢复 `\pagestyle{headings}`；不要恢复
  运行页眉。
- Table 8 的最终横线由 `\bottomrule` 结束 `\endlastfoot`。修改最后一条场景后
  必须检查最终续页确实画出底线，不要重复追加第二个 `\bottomrule`。
- 拓扑图保持完整版心宽度；增加图片后需要重新检查是否出现只剩标题、空白页或跨页图组。
- 图路径和面向读者的说明不得暴露包含 `zh` 的内部目录。

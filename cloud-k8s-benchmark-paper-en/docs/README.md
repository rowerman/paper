# 论文工程说明

## `securitycomm/`

`main.tex` 是当前 SecureComm/Springer LNICST 投稿版入口，负责加载
`llncs.cls`、全局宏包、论文元数据、摘要、关键词和章节文件。默认编译结果
为 `main.pdf`；`main_big.pdf` 是保留的 64 页图表放大版。

修改论文内容时，应先确认上级目录的 `PCloudBench-en.md` 是否为最新英文原稿，
再同步到 `securitycomm/sections/`。修改模板相关布局时不要改写官方
`llncs.cls` 和 `splncs04.bst`。

`references.bib` 是 BibTeX 唯一加载的参考文献数据。不要恢复旧的固定顺序
`sections/references.tex`，它不再属于当前构建链路。

`main.tex` 使用 `url` 的有限字符断行，并只在参考文献组内收紧基线间距。
不要恢复允许任意字母断行的 `xurl`，也不要把行距修改作用到正文。

## `securitycomm/sections/`

- `01-introduction.tex` 至 `06-conclusion.tex`：正文六个章节。
- `appendix.tex`：Appendix A 场景清单和 Appendix B 的 10 个零解场景拓扑图。

章节文件由 `securitycomm/main.tex` 按固定顺序加载。正文修改后需检查跨章节
引用、表格列宽和附录分页。

## `figures/private-cloud-benchmark/`

存放当前正文引用的两张 PDF 图及附录 B 的拓扑图。`securitycomm/sections/`
直接引用正文 PDF 和默认版 `appendix-b/pdf/prv-XX.pdf`；对应的
`prv-XX_big.pdf` 用于保留图表放大版。其余 30 张默认拓扑图不再进入论文 PDF，
但仍用于匿名补充仓库。两组文件用途不同，不能按重复文件删除。

图片文件名被 LaTeX 源码直接引用。替换图像时保持文件名不变，并在修改后检查
灰度效果、图幅尺寸和附录分页。

## 其他目录

- `translation_qa/`：保留的术语表。
- `docs/securitycomm-layout.md`：SecureComm 版式约束和附录编辑说明。
- `AiRecord/`：计划、变更总结和文件差异记录。

## 编译

在 `securitycomm/` 中执行：

```bash
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

默认构建生成 `securitycomm/main.pdf`。编译辅助文件可在构建后用
`latexmk -c` 清理，不应作为项目文件保留。

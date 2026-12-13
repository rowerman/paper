# 论文工程说明

## `main.tex`

负责加载 IEEEtran 会议模板、全局宏包、论文元数据和章节入口。正文按
`sections/01-introduction.tex` 至 `sections/06-conclusion.tex` 的顺序组排，
随后加载参考文献，最后切换到单栏附录。

修改时保持匿名作者信息、章节加载顺序和 IEEEtran 会议模板不变。参考文献
末页通过 `\IEEEtriggeratref{37}` 平衡两栏。

## `sections/`

- `01-introduction.tex` 至 `06-conclusion.tex`：正文六个章节。
- `references.tex`：按正文引用顺序固定排列的 51 条参考文献。
- `appendix.tex`：附录 A 的 40 条场景清单和附录 B 的 40 张拓扑图，使用
  `longtable` 跨页排版。

这些文件由上级目录的 `PCloudBench-en.md` 转换得到。修改内容时应先更新
Markdown 原稿，再同步 LaTeX；避免只改一侧造成正文、表格或引用不一致。

## `figures/private-cloud-benchmark/`

存放正文引用的两张图片及 `appendix-b/pdf/` 下的 40 张场景拓扑图。正文图片
与上级目录 `figures/private-cloud-benchmark/zh/figure1.png` 和 `figure2.png`
保持一致，拓扑图与上级目录 `appendix-b/pdf/` 保持一致。替换图片时保留现有
文件名，避免改动正文中的图片引用。

附录 B 将拓扑图直接嵌入表格，每页显示多张图，不输出或链接本地文件路径。

## 编译

在项目根目录执行：

```bash
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

编译环境为 TeX Live 2026，输出为 23 页 `main.pdf`。当前版包含 10 个表格
浮动体、2 幅正文图、40 张拓扑图和 51 条参考文献。

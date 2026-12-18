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

## `securitycomm/`

`main.tex` 是 SecureComm 2027 使用的 Springer LNICST 入口，加载官方
`llncs.cls`、论文元数据、摘要、关键词和正文。`sections/` 是与 IEEE 版内容
一致的六个正文章节、附录和参考文献。

这些文件只改变单栏模板所需的浮动体、列宽和附录横向页面等版式设置；修改
正文时应同时比较两套 `sections/`，避免内容分叉。

## `figures/private-cloud-benchmark/`

存放正文引用的两张图片及 `appendix-b/pdf/` 下的 40 张场景拓扑图。正文图片
与上级目录 `figures/private-cloud-benchmark/zh/figure1.png` 和 `figure2.png`
保持一致，拓扑图与上级目录 `appendix-b/pdf/` 保持一致。替换图片时保留现有
文件名，避免改动正文中的图片引用。

附录 B 将拓扑图直接嵌入表格，每页显示多张图，并保留原稿中的 Mermaid
源文件与导出 PDF 相对路径说明。

## 编译

在项目根目录执行：

```bash
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

编译环境为 TeX Live 2026，输出为 24 页 `main.pdf`。当前版包含 10 个表格
浮动体、2 幅正文图、40 张拓扑图和 51 条参考文献。

SecureComm/LNICST 版在 `securitycomm/` 中执行：

```bash
latexmk -pdf -interaction=nonstopmode -halt-on-error \
  -jobname=PCloudBench-SecureComm main.tex
cp PCloudBench-SecureComm.pdf ../PCloudBench-SecureComm.pdf
```

输出为项目根目录的 38 页 `PCloudBench-SecureComm.pdf`，不会覆盖
`main.pdf`。

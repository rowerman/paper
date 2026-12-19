# EAI SecureComm Submission

## 负责功能

`cloud-k8s-benchmark-paper-en/securitycomm/` 保存 Springer LNICST 投稿版源码。该版本以 30 页为上限，正文目标为 20 页以内，附录 B 使用竖版单列拓扑图。

## 调用关系

- 由 `pdflatex -> bibtex -> pdflatex -> pdflatex` 编译。
- 从 `cloud-k8s-benchmark-paper-en/figures/private-cloud-benchmark/` 读取论文插图。
- 参考文献来自同目录的 `references.bib`。

## 修改注意

- 不得改动实验数据、核心结论、匿名信息和现有 `alt` 文本。
- 附录 B 图片保持 `width=\textwidth`，不得改用双图并排；三张长图的宽高比保持在 2–3:1。
- 修改插图源后必须重新导出最终 PDF；拓扑图文字经轮廓转换后不能搜索，必须保留对应的 `alt` 文本。
- 每次调整浮动体或间距后都要重新检查总页数、正文结束页、`Overfull \hbox`、未定义引用和字体嵌入。

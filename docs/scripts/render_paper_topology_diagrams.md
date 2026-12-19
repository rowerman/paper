# render_paper_topology_diagrams.py

## 负责功能

为无法由 Mermaid 自动排成可读宽高比的长拓扑图提供固定布局，当前生成 `prv-12`。

## 调用关系

- 由开发者直接运行，不参与论文编译。
- 写入 `cloud-k8s-benchmark-paper-en/figures/private-cloud-benchmark/appendix-b/pdf/prv-12.pdf`。
- 输出后使用 `outline_pdf_fonts.py` 将文字转为矢量轮廓。

## 修改注意

- 节点、编号动作和连线含义必须与 `prv-12.mmd`、附录图注及 `alt` 文本保持一致。
- 页面宽高比不得超出 2–3:1；节点填充、边框、箭头和动作标签底色必须与相邻 Mermaid 拓扑图保持一致。

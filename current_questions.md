验证完成。四步编译退出码均为 0；未改动论文正文、科学结论、实验数据或 references.bib。

## 编译与日志

| 步骤 | 命令 | 退出码 |
|---|---|---:|
| 1 | pdflatex main.tex | 0 |
| 2 | bibtex main | 0 |
| 3 | pdflatex main.tex | 0 |
| 4 | pdflatex main.tex | 0 |

- main.blg：使用 51 条文献，warning$ = 0，无 Warning/Error。
- main.log：无 Error、无未定义 citation/reference、无 Overfull \hbox，也没有 Overfull \vbox。
- 最终日志仍存在：
  - aliascnt 宏包已过时 Warning；
  - amsmath 重定义 \vec Warning；
  - Label(s) may have changed Warning；
  - 2 条 Underfull \vbox 和 1 条 Underfull \hbox。
- Table 4、Table 7 和 ref38 均未产生 Overfull。

## 引用一致性

- 正文共有 96 次 citation 命令，覆盖 51 个唯一键。
- references.tex、references.bib、main.bbl 和 main.aux 均为相同的 ref01–ref51 集合，缺失 0、多余 0、漏引 0；51 条标题归一化后全部匹配。
- 正文未发现错误的硬编码编号。只有 Appendix A、Appendix B 两处硬编码附录名，当前分别正确对应 Scenario Inventory 和 Topology Diagrams；其余 Section/Table/Figure 均通过 \ref。

以下列出 19 篇 and others 文献根据本地 PDF 首页建议补全或订正的内容；完成后均应删除 and others：

- ref01：补 Jinkun Ji、Yuanlong Cao、Xiapu Luo。
- ref04：将 W.J. Zhao 订正为 Wencheng Zhao；补 Jiashui Wang、Wei Ruan。
- ref05：将 Huayong Kong 订正为 He Kong，将 Bing Wu 订正为 Bingzhen Wu。
- ref06：现有 6 位作者已完整，仅删除 and others。
- ref07：补 Brendan Dolan-Gavitt、Sandeep Kumar Shukla、Prashanth Krishnamurthy、Farshad Khorrami、Ramesh Karri、Muhammad Shafique。
- ref08：建议将 Xue-Song Bai 规范为 Xuesong Bai、P. David Marshall 规范为 David Marshall；补 Adith Swaminathan、Zhou Li。
- ref10：补 Francesco Balassone、Alfonso Glera-Picón、Unai Ayucar-Carbajo、Stefan Rass、Martin Pinzger、Endika Gil-Uriarte。
- ref11：将 Le Ngoc Bao 订正为 Le Tran Gia Bao；补 Phan The Duy。
- ref12：现有 6 位作者已完整，仅删除 and others。
- ref13：补 Boyuan Chen、Max Yin、Siddharth Garg、Prashanth Krishnamurthy、Farshad Khorrami、Ramesh Karri、Muhammad Shafique。
- ref14：补 Eliot Jones、Gashon Hussein、Samantha Liu、Donovan Jasper、Pura Peetathawatchai、Ari Glenn、Vikram Sivashankar、Daniel Zamoshchin、Leo Glikbarg、Derek Askaryar、Mike Yang、Teddy Zhang、Rishi Alluri、Nathan Tran、Rinnara Sangpisit、Polycarpos Yiorkadjis、Kenny Osele、Gautham Raghupathi、Dan Boneh、Daniel E. Ho、Percy Liang。
- ref15：现有 6 位作者已完整；PDF 中写作 Idilio Drago，可据此规范姓名，随后删除 and others。
- ref16：将 D.R. Bowman 订正为 Dylan Bowman、Hui Li 订正为 Philip Li；补 Richard Fang、Conner Jensen、Eric Ihli、Jason Benn、Jet Geronimo、Avi Dhir、Sudhit Rao、Kaicheng Yu、Twm Stone、Daniel Kang。
- ref17：现有 6 位作者已完整，仅删除 and others；前两位可统一为 Ruozhao Yang、Mingfei Cheng。
- ref18：补 Tolga H. Dur、Sam Deverett、John Wilkinson、Jason Gwartz、Harry Coppock。
- ref20：补 Brendan Dolan-Gavitt、Sandeep Kumar Shukla、Prashanth Krishnamurthy、Farshad Khorrami、Ramesh Karri、Muhammad Shafique。
- ref22：补 Shuqiao Zhang、Junyi Liu、Jianguo Zhao、Renyang Liu、Haoran Ou、Yuqiang Sun、Jiancheng Zhang、Yutong Jiao、Kunshu Song、Chao Zhang、Fan Shi、Hongda Sun、Rui Yan、Cheng Huang。
- ref32：补 Han Qiu、Tianwei Zhang。
- ref35：补 Lifan Guo、Feng Chen、Chi Zhang。

## 篇幅与视觉检查

- 总 PDF 46 页。正文从 p.1 到 Conclusion 结束于 p.19，References 从 p.19 中部开始，Appendices 为 p.22–46。按正文结束页计为 19 页；若仅计 References 起始页之前的完整页则为 18 页，两种口径均在 12–20 页内。
- Abstract 为 139 词；即使将连字符两侧拆开计数也只有 147 词，满足 ≤150 词。
- p.1 关键词使用中点 · 分隔，格式正确。
- p.3–4 的 Table 1 仍会打断 2.1 末句：p.3 结束于 reconnaissance toolchains [4,，p.4 插入 Table 1 后才继续 14,32]. Finally, ...。
- Table 4 已合并为单表，学术框架和开源项目以分组行区分；表格与版心左右对齐，无溢出。
- Table 6、Table 7 的 Total 上方均有清晰分隔线，列宽和数字对齐正常。
- ref38 在新 main.bbl 中为第 23 条，长 URL 可在路径边界自然换行，未越界。
- 附录 B 横向页面方向正确，图像为矢量文字、不模糊；但图内实际字号约 2.2–5.9 pt，中位数约 2.95 pt，打印阅读明显偏小。
- Fig. 1–42 连续编号、无跳号、无重复：正文 Fig. 1–2，附录 B 为 Fig. 3–42。

## 通过项

- 四步编译全部退出码 0，BibTeX 51 条无警告。
- 无 Error、未定义引用、Overfull \hbox/\vbox。
- 51 条文献全部存在、标题匹配、正文无漏引。
- Abstract、正文页数符合限制。
- p.1 关键词、Table 4、Table 6、Table 7、ref38、横向页方向和 Fig. 编号全部通过。
- 正文没有指向错误的硬编码引用。

## 需微调项

1. 调整 Table 1 的位置，避免切断 2.1 末句。
2. 放大或重排附录 B 图内文字，当前约 3 pt 字号偏小。
3. 最终日志仍有 Label(s) may have changed；若要求零警告日志，可再执行一次 pdflatex main.tex 检查标签是否稳定。
4. 按上述首页核实结果补全 19 篇文献的完整作者名单，并订正 ref04、ref05、ref08、ref11、ref16 等条目中的姓名差异
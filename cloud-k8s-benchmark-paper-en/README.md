# PCloudBench Paper Typesetting

当前投稿版使用 `securitycomm/` 中的 SecureComm/Springer LNICST 排版工程。根目录不再保留旧 IEEEtran 版本。

## 文件布局

- `securitycomm/main.tex`：当前 LaTeX 入口。
- `securitycomm/sections/`：正文、附录和章节输入文件。
- `securitycomm/references.bib`：由 BibTeX 使用的参考文献数据库。
- `securitycomm/main.pdf`：当前默认编译结果。
- `securitycomm/main_big.pdf`：图表放大后的 64 页并行版本。
- `figures/private-cloud-benchmark/`：正文图和附录拓扑图；`*_big.pdf` 是对应的放大版资源。
- `translation_qa/terminology-glossary-final-v7.xlsx`：保留的术语表。
- `docs/`：工程结构、依赖和编辑说明。

`securitycomm/main.tex` 当前引用默认拓扑图。`*_big.pdf` 与 `main_big.pdf` 作为并行放大版本保留，不应在常规构建前覆盖默认图。

## 编译

在 `securitycomm/` 中执行：

```bash
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

构建完成后可删除辅助文件：

```bash
latexmk -c
```

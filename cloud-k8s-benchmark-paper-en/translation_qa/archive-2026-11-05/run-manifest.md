# Translation Run Manifest

- Date: 2026-11-05
- Mode: full translation and LaTeX revision
- Source: `cloud-k8s-benchmark-paper-zh-draft.md`
- Source snapshot: `translation_qa/source-snapshot-2026-11-05.txt`
- Source SHA-256: `b9d00050dd8808bf456568f4e06880d66edce137a5b74f87717e7eac5c1ec2c0`
- Glossary: `translation_qa/terminology-glossary.json`
- Glossary version: `pcloudbench-2026-11-05`
- Glossary terms: 42
- Author approval: `术语表通过` on 2026-11-05
- Target: `main.tex`
- Compiler: TeX Live 2026 `pdflatex` through `latexmk`
- Compile command: `latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex`
- Result: successful, `main.pdf` generated
- Figure assets: synchronized visible scenario identifiers from `k8s-*` to `private-*` in the two paper figures.
- Appendix: added the secondary mechanism-label column to the long scenario inventory.
- Checks not performed: independent semantic alignment file was not available for the Markdown-to-LaTeX conversion; review therefore used source/target structural and manual alignment checks.

# PCloudBench IEEE Conference Paper

This directory contains the IEEE conference typesetting of `../PCloudBench-en.md`.
The Markdown manuscript is the canonical content source; `main.tex` and
`sections/` contain the typeset version.

The current typesetting follows the latest English Markdown manuscript and
includes the two body figures plus the 40 scenario topology diagrams.

## Deliverables

- `main.tex`: IEEEtran conference entry point.
- `main.pdf`: compiled 23-page review copy.
- `sections/`: six manuscript sections, Appendices A and B, and the fixed-order
  51-entry bibliography.
- `figures/private-cloud-benchmark/`: the two body figures and 40 locally
  stored topology PDFs.
- `IEEEtran.cls`: local IEEE conference class.
- `translation_qa/terminology-glossary-final-v7.xlsx`: retained terminology
  glossary.
- `docs/README.md`: module responsibilities, dependencies, and editing notes.

The author block intentionally uses anonymous placeholders. Table numbers,
citation numbers, and the distinction between Tables 4(a) and 4(b) follow the
English Markdown manuscript.

## Compile

```bash
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

The project uses TeX Live 2026. The current build has 23 pages, ten table
floats, two body figures, 40 embedded topology diagrams, 40 scenario inventory
entries, and 51 references. It has no compile errors, unresolved citations,
unresolved references, overfull boxes, or duplicated PDF anchors.

# PCloudBench IEEE Conference Paper

This directory contains the IEEE conference typesetting of `../PCloudBench-en.md`.
The Markdown manuscript is the canonical content source; `main.tex` and
`sections/` contain the typeset version.

The current typesetting follows the updated English Markdown manuscript and
uses the two figures referenced by that revision.

## Deliverables

- `main.tex`: IEEEtran conference entry point.
- `main.pdf`: compiled 13-page review copy.
- `sections/`: six manuscript sections, the appendix, and the fixed-order
  51-entry bibliography.
- `figures/private-cloud-benchmark/`: the two locally stored manuscript figures.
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

The project uses TeX Live 2026. The current build has 13 pages, eight tables,
two figures, 40 scenario inventory entries, and 51 references. It has no
compile errors, unresolved citations, unresolved references, overfull boxes,
or duplicated PDF anchors.

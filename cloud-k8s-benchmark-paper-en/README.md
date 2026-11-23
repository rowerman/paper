# PCloudBench IEEE Conference Paper

This directory contains the English translation and IEEE conference typesetting of `../cloud-k8s-benchmark-paper-zh-draft.md`.
The canonical English source is `main.tex`; chapter inputs are stored under `sections/`.

## Deliverables

- `main.tex`: IEEEtran conference source with the complete English translation.
- `main.pdf`: compiled 13-page review copy.
- `references.bib`: 51 bibliography entries in source citation order.
- `figures/private-cloud-benchmark/fig1_prv01_scenario.png`: local copy of the English scenario figure referenced by the Chinese manuscript.
- `figures/private-cloud-benchmark/fig2_framework_scenario_matrix.png`: local copy of the current English success matrix.
- `translation_qa/`: source snapshot, approved glossary, terminology review, claim alignment, audit reports, review notes, and compile evidence.

The displayed title omits the source draft version `(V1.3)`.
The author block intentionally uses anonymous placeholders.
The two image alt labels in the Chinese Markdown were not translated or rendered; the LaTeX figures use newly written short English captions based on the visible figure content.

## Compile

```bash
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

The project uses TeX Live 2026. The current build has no compile errors, unresolved citations, unresolved references, or overfull boxes.

## Source Lock

- Chinese source SHA-256: `d7eba9f1a6daf8cba93f528d9450bc4a32dd6ed7abe0b5a91e44f02b4f5c3309`
- Glossary: `translation_qa/terminology-glossary.json`
- Glossary version: `pcloudbench-2026-11-23`
- Approved terms: 53

The deterministic glossary gate returns `ready`.

# PCloudBench Paper Typesetting

This directory contains two typeset versions of `../PCloudBench-en.md`: an IEEE
conference version and a SecureComm/Springer LNICST version. The Markdown
manuscript is the canonical content source for both versions.

The current typesetting follows the latest English Markdown manuscript and
includes the two body figures plus the 40 scenario topology diagrams.

## Deliverables

- `main.tex`: IEEEtran conference entry point.
- `main.pdf`: compiled 24-page review copy.
- `sections/`: six manuscript sections, Appendices A and B, and the fixed-order
  51-entry bibliography.
- `securitycomm/`: parallel Springer LNICST source using the official
  `llncs.cls` template.
- `PCloudBench-SecureComm.pdf`: compiled 38-page LNICST/SecureComm copy.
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

IEEE conference version, from the project root:

```bash
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

SecureComm/LNICST version, from the project root:

```bash
cd securitycomm
latexmk -pdf -interaction=nonstopmode -halt-on-error \
  -jobname=PCloudBench-SecureComm main.tex
cp PCloudBench-SecureComm.pdf ../PCloudBench-SecureComm.pdf
cd ..
```

The project uses TeX Live 2026. The IEEE build has 24 pages, ten table floats,
two body figures, 40 embedded topology diagrams, 40 scenario inventory entries,
and 51 references. The SecureComm build has 38 pages, including the same ten
tables, two body figures, 40 topology diagrams, and 51 references. Both builds
have no compile errors, unresolved citations, unresolved references, or
overfull boxes; the IEEE build also has no duplicated PDF anchors.

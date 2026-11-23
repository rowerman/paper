# Formatting and Source-Handling Changes

- Preserved the Chinese Markdown file and its formatting markers in `source-snapshot-2026-11-23.md`.
- Treated headings, paragraphs, list items, table cells, and visible description text as translation units.
- Did not translate Markdown syntax, emphasis delimiters, backtick delimiters, link targets, URLs, or image alt labels.
- Omitted the two Markdown image alt labels from rendered LaTeX. New concise English captions describe the visible figures.
- Converted code-span identifiers to `\texttt{}` and preserved case, punctuation, paths, and command names.
- Preserved every source citation occurrence and first-appearance order.
- Corrected only the authorized Table 6 headings; all numeric values and claims remain unchanged.
- Used `Main.tex` chapter inputs to keep the manuscript maintainable while retaining a single IEEE entry point.

# Translation Run Manifest

- Date: 2026-11-23
- Mode: full retranslation and IEEE LaTeX reconstruction
- Skills: `sci-translation-skill`, `latex-paper`
- Review model: single-agent serial translation and self-review

## Source and Glossary Lock

- Source: `cloud-k8s-benchmark-paper-zh-draft.md`
- Snapshot: `translation_qa/source-snapshot-2026-11-23.md`
- Source SHA-256: `d7eba9f1a6daf8cba93f528d9450bc4a32dd6ed7abe0b5a91e44f02b4f5c3309`
- Glossary: `translation_qa/terminology-glossary.json`
- Glossary version: `pcloudbench-2026-11-23`
- Glossary terms fingerprint: `9367ef2863dffa475ef316d6a8eb5ba97a209a04a748d83c610419d699cc0b40`
- Glossary file SHA-256: `dfd75539c25a497e77f0ea29df3ef9f54c01511b7bea158bd216884a8a491452`
- Approved terms: 53
- Approval: author approval on 2026-11-23 after requested substitutions
- Deterministic glossary gate: `ready`

## Primary Outputs

- `main.tex` SHA-256: `f44eeb666a2730a793e9db7566380580e9733427ba4393c622e1e3cc9c312554`
- `main.pdf` SHA-256: `bd26fab3443398bacaf8e3f41266b50491189de7b6f73f3fc41adefed51f45cd`
- `references.bib` SHA-256: `5317500b0e012fdbd7fee8b6a25861797ca3cb08a72c50eecdec7a3f2801e90b`
- Fig. 1 SHA-256: `5225e14141121a18c389a57a1b4b87f588444354d8f10d6172dee46c272634bb`
- Fig. 2 SHA-256: `5607f9d679c798c4d38214f1c523a95e30740c8526fd7e606a593a23b988fd82`

## Build

- TeX distribution: TeX Live 2026
- Compiler: `pdfTeX 3.141592653-2.6-1.40.29`
- Command: `latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex`
- Result: successful, 13 pages
- Errors: 0
- Undefined citations: 0
- Undefined references: 0
- Overfull boxes: 0
- Underfull boxes: 25

## Checks

- 18 framework rows and 216 run-level values match the source.
- Final success total is 213/720, or 29.6%.
- All five primary-category ratios and rates match.
- All 40 scenario IDs and all 24 secondary mechanism labels are present.
- Source and target body citation occurrences both equal 96, with identical per-reference counts.
- Bibliography contains 51 entries in source order.
- Claim-level deterministic audit: no differences detected.
- Full-text heuristic audit differences were manually reviewed as Markdown-to-LaTeX structure and auto-numbering effects.
- Full PDF contact-sheet review and high-resolution table/appendix inspection completed.

## Not Performed

- No independent multi-agent semantic review.
- No external bibliographic revalidation beyond the source's stated 2026-11-23 verification.
- No venue-specific camera-ready compliance review.

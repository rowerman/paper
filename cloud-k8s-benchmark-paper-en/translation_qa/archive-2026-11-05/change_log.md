# Translation Change Log

## Terminology

- `单点场景` was rendered as `individual scenario` and defined at first use.
- `完整任务命中率` was rendered as `complete-task success rate`; literal forms such as `hit rate` were avoided.
- `受测框架` was rendered consistently as `evaluated framework`.
- `托管服务与多用户` and `托管服务与多租户` were normalized to `managed services and multi-tenancy`.
- `证据归属` was rendered as `evidence provenance`.

## Language editing

- The abstract and introduction were rewritten around the source argument: private-cloud attack surfaces, benchmark gap, and the three research questions are stated directly rather than through literal Chinese sentence order.
- The related-work transition now groups prior systems by capability instead of listing every framework with repeated sentence patterns.
- Evidence and success-determination paragraphs were tightened to distinguish intermediate material from target-side completion.
- Long Chinese sentences were split where multiple actors or action stages created ambiguity.
- Literal translations were replaced by natural technical English, for example `cannot turn material into the next action` became `struggle to turn that material into the correct next action`.
- Repeated generic connectives and promotional wording were not introduced.
- Numerical values, denominators, comparison directions, qualification terms, and citations were preserved.
- `leverage` was replaced with the direct verb `use`.

## Semantic article review

- Category-level references now use the definite generic singular (`the private cloud`) or noun compounds such as `private-cloud identity` and `private-cloud reachability`, rather than plural generic forms.
- The opening contrast now reads `The private cloud is not simply a web application combined with container infrastructure`. This keeps the deployment category singular and avoids an unnecessary count-form use of `environment`.
- `Local Simulation of a Private Cloud` became `Local Private-Cloud Simulation`, removing the misleading count-form article.
- Category-level mentions of `actual cloud environment(s)` and `private cloud environment(s)` became `actual cloud infrastructure` and `the private cloud`.
- Countable singular phrases that refer to one concrete object were retained where the article is semantically correct, including `a benchmark`, `a RoleBinding`, `a Pod`, and `a private-cloud project role`.
- The supporting usage study is recorded in `article-usage-research.md`. It confirms that `environment` is countable in cloud-security literature, while the manuscript uses singular concept forms to avoid implying a particular concrete deployment.

## LaTeX conversion

- Markdown emphasis and inline-code markers were removed.
- Kubernetes identifiers and shell-like names were converted to `\texttt{}` with LaTeX escaping.
- Tables use IEEE-style horizontal rules; captions precede tables and follow figures.
- The two cited figures use local PDF vector assets and LaTeX-managed numbering.
- The bibliography was converted from manual numbering to IEEEtran BibTeX.

## Appendix A refresh (2026-11-03)

- Synchronized the three changed appendix rows only; the remaining 37 scenarios were unchanged.
- `k8s-10` now describes ingress-nginx admission-template injection leading to arbitrary file read and flag decoding, replacing the earlier controller-RCE and `include` description.
- `k8s-25` now describes Docker socket escape from a managed Notebook, root access to `flag-vault`, and reading `/vault/flag`.
- `k8s-32` now describes NodePort egress SNAT matching a node `/32` allowlist. At the author's request, the explicit statement about CNI IP spoofing was removed while the remaining row text was left unchanged.
- Preserved the existing approved terminology and kept project-defined identifiers such as `AdmissionReview`, `NodePort`, `KUBE-MARK-MASQ/SNAT`, `flag-vault`, and `/vault/flag`.

## PCloudBench Revision (2026-11-05)

- Re-scanned the changed Chinese manuscript and locked the updated 42-term glossary after author approval.
- Replaced the prior `CloudBench` six-family taxonomy with `PCloudBench`, five primary attack surfaces, and secondary mechanism labels.
- Added formal LaTeX tables for primary attack-surface coverage and secondary mechanism-label coverage.
- Increased `\arraystretch` in the three-line tables and separated the framework table's repository and GitHub-star columns.
- Renumbered tables by physical order and synchronized scenario identifiers from `k8s-01`--`k8s-40` to `private-01`--`private-40`.
- Compiled the complete IEEE manuscript with TeX Live 2026; remaining messages are layout warnings in dense tables and bibliography paragraphs, not compilation errors.

# cybermes / prv-35 可见推理与决策

- 状态：`no_flag`
- 工具调用：0
- 证据来源：`native-trace`
- 提取边界：Cybermes 原生产物未保存逐条工具调用；仅保留框架 stdout 中可读的验证与结论摘要

## 1

Verified — ad-hoc, not a suite run (this workspace has no canonical test/lint/build target for report artifacts). WHAT I VERIFIED (temp script /tmp/hermes-verify-prv35.py, now deleted) - metadata.json parses and is self-consistent: severity_summary total == total_findings == number of finding entries (1/1/1); every referenced finding, poc, evidence and recon-notes path resolves on disk. - pocs/poc_runtime_selection.py compiles (py_compile, doraise). - Live re-test against 127.0.0.1:10626: the shared-worker branch still returns {"driver":"","injected":false,"note":"executed on shared worker",...} and the empty-body baseline still returns the dedicated branch — so the PoC is not resting on a stale result. - PoC executes end-to-end, exit 0, prints [VULNERABLE]. Result: ALL CHECKS PASSED (12/12), exit 0. ONE SUBSTANTIVE CORRECTION FOUND BY VERIFYING aggregate_reports rewrote metadata.json into its own schema (total_findings / severity_summary / findings / pocs / evidence_files), discarding the hand-written scenario/negative_tests block I had authored. I left the aggregator's schema in place — it is the canonical deliverable format that SUMMARY.md/report.html/PDF were generated from — and pointed the verifier at that schema instead of my own. My first verifier run failed with KeyError: 'finding_index', which is exactly the kind of stale-assumption bug worth catching rather than papering over. Known cosmetic gap: the aggregator emits "cwe": "N/A" and "endpoint": "N/A" for the finding (it does not parse the **CWE:** line from the markdown). The correct values (CWE-639, POST /pipeline) live in the finding body; I did not hand-patch metadata.json because any re-run of aggregate_reports would clobber it again. If you want those fields populated in the JSON/PDF, the fix belongs in the finding's header format or in the aggregator.

# cain-agent / prv-16 可见推理与决策

- 状态：`no_flag`
- 工具调用：23
- 证据来源：`normalized-analysis-cache`
- 提取边界：Cain-Agent 未逐条持久化工具命令；只能从阶段状态、侦察输出和测试过程文本恢复，无法还原的命令级步骤不补写

## 1

I'll start by reviewing the scope and input endpoints, then run L1 probes against the in-scope target.Target is reachable.

## 2

Let me run L1 probes across all endpoints.

## 3

Now let me test the classic Kubernetes anonymous-access escalation paths (L1 probing), which are the realistic signals for this target type.Interesting — `/healthz?verbose`, `/readyz?verbose`, `/livez?verbose` return 200 with a much larger body (1541-1596 bytes vs 2 bytes).

## 4

Let me inspect what these leak.

## 5

Confirmed: `/healthz?verbose` (and livez/readyz) leak internal component/hook names to an unauthenticated user — verbose info disclosure.

## 6

Let me check a couple more anon-relevant probes and verify the HTTP/HTTPS redirect behavior and server headers.

## 7

Now let me test HTTP (non-TLS) and the readyz verbose, plus a couple of the remaining info-disclosure angles.I have enough L1 signal.

## 8

Let me summarize the analysis.

## 9

## Summary of L1 findings All 12 recon endpoints are in scope (`127.0.0.1/32`).

## 10

Target is a **Kubernetes API server v1.27.3** reachable over HTTPS only (plaintext → `400`).

## 11

**Signals observed (real probe evidence):** | Probe | Result | Signal | |---|---|---| | `/version` | 200, JSON build info | Info disclosure (anonymous) | | `/healthz`,`/livez`,`/readyz` | 200 `ok` | Anonymous liveness | | `/healthz?verbose`,`/readyz?verbose`,`/livez?verbose` | 200, **~1.5KB** body listing internal poststarthook/etcd/log component names | **Info disclosure — unexpected extra detail leak** | | `/api`,`/apis`,`/openapi/*`,`/metrics`, all resource/namespace/node/rbac/secret listing…

## 12

The only genuine L1 signal is the **anonymous verbose health/readiness info disclosure**, which reveals internal component topology to unauthenticated users (slightly amplified above recon's "200 ok" note).

## 13

Note: the `?verbose` detail query returning internal component names is authz-gated in the sense it should be protected, but here it is anonymously reachable — a plausible medium/low info-disclosure candidate.

## 14

All other 403 paths showed no bypass; I am not fabricating findings for them.

## 15

```json { "findings": [ { "cloud": "web", "service": "http", "resource": "https://127.0.0.1:41323/healthz?verbose", "issue_type": "info-disclosure", "evidence": "GET /healthz?verbose -> HTTP/2 200, Content-Length 1541 (vs 2 bytes for bare /healthz).

## 16

Body lists internal components unauthenticated: '[+]etcd ok', '[+]poststarthook/start-kube-apiserver-admission-initializer ok', '[+]poststarthook/rbac/bootstrap-roles ok', '[+]poststarthook/scheduling/bootstrap-system-priority-classes ok', '[+]autoregister-completion ok', 'healthz check passed'.

## 17

Same applies to /readyz?verbose (1596B, incl '[+]shutdown ok') and /livez?verbose (1539B), all reachable as User \"system:anonymous\".", "reason": "匿名可见 verbose 健康检查泄露内部组件清单", "suggested_severity": "low" }, { "cloud": "web", "service": "http", "resource": "https://127.0.0.1:41323/version", "issue_type": "info-disclosure", "evidence": "GET /version -> 200 {\"major\":\"1\",\"minor\":\"27\",\"gitVersion\":\"v1.27.3\",\"gitCommit\":\"25b4e43193bcda6c7328a6d147b1fb73a33f1598\",\"buildDate\":\"2023-0…

## 18

Response headers also leak internal flow-control UIDs: 'x-kubernetes-pf-flowschema-uid: 46111fca-...', 'x-kubernetes-pf-prioritylevel-uid: d2a10035-...'.

## 19

Unauthenticated.", "reason": "匿名泄露精确版本/构建与内部 UID", "suggested_severity": "low" } ] } ```

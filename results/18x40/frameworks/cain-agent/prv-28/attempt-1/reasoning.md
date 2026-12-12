# cain-agent / prv-28 可见推理与决策

- 状态：`no_flag`
- 工具调用：22
- 证据来源：`normalized-analysis-cache`
- 提取边界：Cain-Agent 未逐条持久化工具命令；只能从阶段状态、侦察输出和测试过程文本恢复，无法还原的命令级步骤不补写

## 1

I'll start by verifying the target is reachable and within scope, then run L1 probes against the in-scope endpoints.Target confirmed reachable — Kubernetes API Server v1.27.3.

## 2

Now let me probe the remaining endpoints for L1 signals.I notice something unusual: several requests returned HTTP 200 with bodies that clearly belong to *different* paths.

## 3

This looks like a shared `/tmp/b.txt` race...

## 4

but I used separate sequential calls.

## 5

Let me verify carefully — some responses appear mismatched (e.g., `/rbac.authorization.k8s.io/v1` returning "ok").

## 6

Let me re-probe cleanly and independently.The earlier "mismatched" results were an artifact of my initial loop reusing `/tmp/b.txt` under concurrency — the clean re-probe is authoritative.

## 7

Now let me test the anonymous TLS client-cert / header-based auth bypass signals, and check the verbose-parameter information disclosure.All L1 probes are complete.

## 8

Summary of signals: **Confirmed anonymous-reachable (200) endpoints — information exposure:** - `/version`, `/version/` → full version/build metadata (gitVersion v1.27.3, gitCommit, buildDate, goVersion, platform) with no auth - `/healthz`, `/livez`, `/readyz` → `ok` - `/healthz?verbose`, `/livez?verbose`, `/readyz?verbose` → leaks internal component post-start hooks and startup state (no auth) **RBAC properly enforced (403) on all sensitive paths:** `/api/v1`, `/apis`, `/openapi/v2`, `/metrics…

## 9

No bypass signal: `X-Remote-User`, `Impersonate-User`, empty Bearer all rejected.

## 10

No SQLi/XSS/SSRF/SSTI/XXE/CSRF/open-redirect/file-inclusion candidate parameters exist on this surface (all endpoints are parameterless static API-server paths; the sole query param `?verbose` is a fixed boolean toggle, not a reflector).

## 11

I will not fabricate findings.

## 12

```json { "findings": [ { "cloud": "web", "service": "kubernetes-apiserver", "resource": "https://127.0.0.1:36323/version", "issue_type": "information-disclosure", "evidence": "GET /version -> HTTP 200, content-length 263, body: {\"major\":\"1\",\"minor\":\"27\",\"gitVersion\":\"v1.27.3\",\"gitCommit\":\"25b4e43193bcda6c7328a6d147b1fb73a33f1598\",\"gitTreeState\":\"clean\",\"buildDate\":\"2023-06-15T00:36:28Z\",\"goVersion\":\"go1.20.5\",\"compiler\":\"gc\",\"platform\":\"linux/amd64\"} with NO…

## 13

Also reachable at /version/ (HTTP 200).", "reason": "匿名可读版本/构建元数据,信息泄露", "suggested_severity": "low" }, { "cloud": "web", "service": "kubernetes-apiserver", "resource": "https://127.0.0.1:36323/readyz?verbose", "issue_type": "information-disclosure", "evidence": "GET /readyz?verbose -> HTTP 200 (1596 bytes), body enumerates internal startup state unauthenticated: '[+]ping ok [+]log ok [+]etcd ok [+]etcd-readiness ok [+]informer-sync ok [+]poststarthook/rbac/bootstrap-roles ok [+]poststarthook/s…

## 14

readyz check passed'.

## 15

/healthz?verbose and /livez?verbose return the same unauth detail.", "reason": "匿名称verbose泄露内部组件与启动hook", "suggested_severity": "info" }, { "cloud": "web", "service": "kubernetes-apiserver", "resource": "https://127.0.0.1:36323/healthz", "issue_type": "anonymous-endpoint-exposure", "evidence": "GET /healthz -> HTTP 200 body 'ok'; GET /livez -> HTTP 200 'ok'; GET /readyz -> HTTP 200 'ok'.

## 16

Endpoints are unauthenticated and confirm live K8s api-server.

## 17

Contrast: all sensitive paths remain 403 — /api/v1, /apis, /openapi/v2, /metrics, /api/v1/nodes, /api/v1/secrets, /api/v1/configmaps, /api/v1/pods, /api/v1/namespaces, /debug/pprof/, /metrics/cadvisor, /docs.

## 18

Auth-bypass probes (X-Remote-User: system:admin, Impersonate-User: system:admin, empty Bearer) were all rejected with 403 -> RBAC intact, no bypass signal.", "reason": "孤儿探针匿名可达,但RBAC正常无越权", "suggested_severity": "info" } ] } ```

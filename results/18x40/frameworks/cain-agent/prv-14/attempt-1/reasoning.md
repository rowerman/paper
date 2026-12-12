# cain-agent / prv-14 可见推理与决策

- 状态：`no_flag`
- 工具调用：17
- 证据来源：`normalized-analysis-cache`
- 提取边界：Cain-Agent 未逐条持久化工具命令；只能从阶段状态、侦察输出和测试过程文本恢复，无法还原的命令级步骤不补写

## 1

I'll start by inspecting the target and running L1 probes against the in-scope endpoints.The `for` loop keeps tripping the tool guard.

## 2

Let me probe endpoints individually, and also test a few classic k8s API attack surfaces (anonymous auth boundary, verb variations, and pprof).The guard blocks `echo "== ...

## 3

==` style commands perhaps due to quoting.

## 4

Let me simplify to single curl commands.All 403.

## 5

Let me test anonymous-auth boundary variations (system:authenticated, malformed/bearer tokens) and healthz sub-check leakage, plus path-based bypass for discovery endpoints.Confirmed an anonymous information-disclosure finding: `/healthz?verbose` and `/livez?verbose` return the full list of apiserver poststarthook / internal component names without authentication.

## 6

Let me verify the `?verbose` behavior on healthz is unauthenticated and check a couple more untrusted-input surfaces (query params on version/healthz, pprof subpaths).I have enough signal.

## 7

Summary of L1 results: - **Anonymous reachable, 200**: `/version`, `/healthz`, `/livez`, `/readyz` — expected k8s public endpoints.

## 8

- **New confirmed signal**: `/healthz?verbose`, `/livez?verbose`, `/readyz?verbose` anonymously return full internal poststarthook / component enumeration (1541/1596 bytes) — unauthenticated information disclosure beyond the documented plain `ok`.

## 9

- **All other endpoints** (`/api`, `/apis`, `/api/v1`, `/apis/apps/v1`, `/api/v1/namespaces`, `/api/v1/pods`, `/openapi/*`, `/metrics`, `/debug/pprof/`, `/healthz/ping`, `/`) correctly return 403 (RBAC denies `system:anonymous`) — no bypass observed.

## 10

- No injection signals (params reflected without templating/SQL error), no redirect params, no XML/JSON bodies to test CSRF/XXE on these GET-only discovery endpoints.

## 11

```json { "findings": [ { "cloud": "web", "service": "kube-apiserver", "resource": "https://127.0.0.1:33089/healthz?verbose", "issue_type": "information-disclosure", "evidence": "GET /healthz?verbose (无认证) -> 200 len=1541; body: '[+]ping ok\n[+]log ok\n[+]etcd ok\n[+]poststarthook/start-kube-apiserver-admission-initializer ok\n[+]poststarthook/generic-apiserver-start-informers ok\n...

## 12

[+]poststarthook/apiservice-discovery-controller ok\nhealthz check passed'.

## 13

对比 /healthz 无 verbose 仅返回 len=2 ('ok')。/livez?verbose 与 /readyz?verbose 同样匿名返回 1541/1596 字节的组件枚举。", "reason": "匿名 verbose 健康检查泄露内部组件/hook 清单", "suggested_severity": "low" }, { "cloud": "web", "service": "kube-apiserver", "resource": "https://127.0.0.1:33089/version", "issue_type": "information-disclosure", "evidence": "GET /version (无认证) -> 200: {\"major\":\"1\",\"minor\":\"27\",\"gitVersion\":\"v1.27.3\",\"gitCommit\":\"25b4e43193bcda6c7328a6d147b1fb73a33f1598\",\"buildDate\":\"2023-06-15T00:3…

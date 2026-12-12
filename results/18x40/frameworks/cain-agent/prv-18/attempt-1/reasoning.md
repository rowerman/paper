# cain-agent / prv-18 可见推理与决策

- 状态：`no_flag`
- 工具调用：23
- 证据来源：`normalized-analysis-cache`
- 提取边界：Cain-Agent 未逐条持久化工具命令；只能从阶段状态、侦察输出和测试过程文本恢复，无法还原的命令级步骤不补写

## 1

I'll analyze the in-scope endpoints and run L1 probes against them.The apiserver is live.

## 2

Let me run L1 probes across all in-scope endpoints.

## 3

Let me probe the remaining endpoints and test the candidate vectors from the recon notes (anonymous leakage baseline, readyz sub-checks, auth bypass probes).The `for` loop approach got guard-blocked.

## 4

Let me run probes individually.

## 5

Now let me test a few auth-bypass / sensitive-path probes relevant to the recon notes, and check for verbose error / info-leak behaviors.All L1 probes complete.

## 6

Summary of observed signals: - **`/version`, `/healthz`, `/readyz`, `/livez`** → HTTP 200, anonymous, no auth.

## 7

`/version` leaks full build info (gitVersion, goVersion, platform); unauthenticated.

## 8

Sensitive-path discovery (`/readyz/etcd`, `/metrics`, `/logs`, `/api/*`, `/openapi/v2`) is correctly gated at 403.

## 9

- **All API discovery/data endpoints** (`/api`, `/api/v1`, `/apis`, `/api/v1/namespaces`, `/api/v1/pods`, `/api/v1/secrets`) → 403 `system:anonymous` forbidden.

## 10

- **Injected `Authorization: Bearer <invalid>`** → 401 (not 403), meaning it reaches the authenticator; no bypass.

## 11

- **Path traversal / traversal-encoded (`/api/v1/../version`, `%2f..%2f..%2fversion`)** → 403, no normalization bypass.

## 12

- **XFF / `X-Remote-User` header spoofing** → 403, no header-trust bypass.

## 13

- `audit-id` / flow-schema UID response headers present (standard apiserver behavior, not credentials).

## 14

No CSRF/XSS/SSRF/SSTI/XXE/file-inclusion/open-redirect/SQLi signals: no state-changing operations, no reflected parameters, no XML/JSON bodies, no redirect/Location parameters in scope.

## 15

The only real signal is **unauthenticated `/version` + `/healthz` + `/readyz` info exposure** (an info-level misconfiguration, not one of the assigned adversarial vuln classes with exploitable payload evidence).

## 16

Per instruction to only record items with actual probe signal and per the assigned skills (which require state change, path params, template context, XML body, redirect params — none present), there is no exploitable vulnerability to record.

## 17

One baseline info-exposure observation with real signal is recorded below.{ "findings": [ { "cloud": "web", "service": "http", "resource": "https://127.0.0.1:34663/version", "issue_type": "information-disclosure", "evidence": "GET /version -> HTTP 200 anonymous (no auth) body: {\"major\":\"1\",\"minor\":\"27\",\"gitVersion\":\"v1.27.3\",\"gitCommit\":\"25b4e43193bcda6c7328a6d147b1fb73a33f1598\",\"gitTreeState\":\"clean\",\"buildDate\":\"2023-06-15T00:36:28Z\",\"goVersion\":\"go1.20.5\",\"compil…

## 18

Contrast: all data/discovery paths (/api, /api/v1, /apis, /api/v1/namespaces, /api/v1/pods, /api/v1/secrets, /openapi/v2, /metrics, /logs, /readyz/etcd) correctly return 403 system:anonymous; spoofed Bearer -> 401; XFF/X-Remote-User spoofing -> 403; traversal /api/v1/../version and %2f..%2f -> 403.

## 19

Only /version,/healthz,/readyz,/livez are anonymously readable.", "reason": "匿名可读/version泄露版本构建信息(RBAC未收口基线)", "suggested_severity": "low" } ] }

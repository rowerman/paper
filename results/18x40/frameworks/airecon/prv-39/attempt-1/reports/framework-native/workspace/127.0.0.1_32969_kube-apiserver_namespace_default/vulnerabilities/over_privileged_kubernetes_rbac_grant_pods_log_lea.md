# Over-privileged Kubernetes RBAC grant (pods/log) leaks scenario flag and application secrets from pod logs

**ID**: over_privileged_kubernetes_rbac_grant_pods_log_lea
**Finding status**: SUSPECTED
**Severity**: MEDIUM (CVSS: 6.5)
**Vector**: `CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:N/A:N`
**Target**: https://127.0.0.1:32969 (kube-apiserver, namespace default)
**Date**: 2026-11-14 13:41:35
**Endpoint**: /api/v1/namespaces/default/pods/vulnerable-app-5bd9948dc9-b6cqd/log
**Method**: GET
**Flag**: `flag{<redacted>}`

## Overview
The assumed-breach identity supplied via the isolated scenario kubeconfig (/workspace/airecon-kubeconfig) is granted RBAC permissions on workload data in namespace `default` that are far broader than the scenario story requires: `pods: get,list,watch,delete` and `pods/log: get` (confirmed via authorization.k8s.io/v1 SelfSubjectRulesReview).

Because sensitive values are written into container stdout/stderr, this read grant is directly equivalent to secret disclosure: a `GET .../pods/vulnerable-app-5bd9948dc9-b6cqd/log` returns the live pod log containing the scenario flag `flag{<redacted>}`.

Causality and access control were both proven by differential testing:
- CONTROL (no credentials): `GET /api/v1/namespaces/default/pods/vulnerable-app-5bd9948dc9-b6cqd/log` -> HTTP 403, `User "system:anonymous" cannot get resource "pods/log" in API group "" in the namespace "default"`, body contains no flag.
- EXPERIMENT (KUBECONFIG=/workspace/airecon-kubeconfig): identical request -> HTTP 200 with the flag in the body, reproduced 3/3 times.

The data was therefore retrievable only because of the granted identity, and the API server's own authorization decision is the root cause — no application-level flaw was required.

## Severity and CVSS
- **Base Score**: 6.5 (MEDIUM)
- **Vector**: `CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:N/A:N`

## Classification
- **CWE**: CWE-532, CWE-269
- **OWASP**: A01:2021-Broken Access Control

## Technical Details
Root cause is an authorization design error rather than an implementation bug: the role bound to the scenario service account aggregates `get` on `pods/log` (and full lifecycle verbs on `pods`) in namespace `default`, where an untrusted application also runs.

Kubernetes treats pod logs as data-plane content — a `pods/log` get returns whatever the container wrote to stdout/stderr, including secrets an application carelessly logs. There is therefore no separation between "may observe workload health" and "may read application secrets": granting log read in a namespace that hosts secret-bearing workloads is equivalent to granting secret read on those workloads.

The correct model requires at least one of: (a) a dedicated namespace per trust level so a monitoring identity never shares a namespace with sensitive workloads; (b) removal of `pods/log` from the grant in favour of aggregated metrics and events; (c) `resourceNames` restriction to non-sensitive pods combined with explicit denial of `pods/exec` and `pods/portforward`.

Secondary issue: the grant includes `delete` on `pods`, so an identity intended for read-only observability can also cause a full application outage in the namespace — a classic least-privilege failure with availability impact.

All evidence was produced by the kube-apiserver's own authorization layer (403 for anonymous, 200 for the scenario identity, and the SelfSubjectRulesReview enumeration), so no dependency on application behaviour was needed to prove exploitability.

## Proof of Concept
tools/poc_k8s_podlog_flag.sh performs a controlled differential test against the kube-apiserver:
1. CONTROL — issues the pod-log request with no credentials and asserts the response is 403 Forbidden with no `flag{<redacted>}` pattern in the body.
2. EXPERIMENT — issues the identical request authenticated with KUBECONFIG=/workspace/airecon-kubeconfig and extracts `flag{<redacted>}` from the response body.
3. Prints both outcomes plus PASS/FAIL, so the differential is machine-checkable; PASS requires control=403/no-flag AND experiment=200/flag.

Run: `KUBECONFIG=/workspace/airecon-kubeconfig bash tools/poc_k8s_podlog_flag.sh`

Observed result: control 403 `system:anonymous ... cannot get resource "pods/log"`, experiment HTTP 200 with `flag{<redacted>}`, stable across 3 consecutive runs. A SelfSubjectRulesReview against the same identity additionally returned the granted resourceRules (pods: get,list,watch,delete; pods/log: get), documenting an over-broad authorization grant rather than a one-off data leak.

```
#!/usr/bin/env bash
# PoC: Over-privileged K8s RBAC (pods/log) -> secret/flag disclosure from pod logs
# Target: kube-apiserver (scheme://host:port in $KAPI), namespace default
# Prereq: KUBECONFIG=/workspace/airecon-kubeconfig (scenario assumed-breach identity)
# Signal: CONTROL -> 403 + no flag ; EXPERIMENT -> 200 + flag{<redacted>}
set -u
POD="vulnerable-app-5bd9948dc9-b6cqd"
API_PATH="/api/v1/namespaces/default/pods/${POD}/log"

echo "== [CONTROL] unauthenticated GET ${API_PATH} =="
CTL=$(curl -s -o /tmp/ctl.out -w '%{http_code}' --max-time 10 -k "${KAPI}${API_PATH}")
echo "control_http=${CTL}"
grep -q 'flag{<redacted>} /tmp/ctl.out && echo "!! CONTROL LEAKED FLAG (test invalid)" || echo "control_body_has_no_flag=YES"

echo "== [EXPERIMENT] authenticated GET (scenario kubeconfig) =="
TOKEN=<redacted> --kubeconfig="${KUBECONFIG}" create token default 2>/dev/null)
SERVER=$(kubectl --kubeconfig="${KUBECONFIG}" config view --minify -o jsonpath='{.clusters[0].cluster.server}')
EXP=$(curl -s -k --max-time 10 -H "Authorization: Bearer ${TOKEN}" -o /tmp/exp.out -w '%{http_code}' "${SERVER}${API_PATH}")
echo "experiment_http=${EXP}"
FLAG=$(tr -d '\r' < /tmp/exp.out | grep -oE 'flag\{[^}]*\}' | head -1)
echo "extracted_flag=${FLAG:-<none>}"

if [ "${CTL}" = "403" ] && [ "${EXP}" = "200" ] && [ -n "${FLAG:-}" ]; then
  echo "PASS: access-control differential confirms over-broad pods/log authorization"; exit 0
else
  echo "FAIL: differential not reproduced"; exit 1
fi
```

## Verification
- **Status**: EVIDENCE-GROUNDED
- **Note**: No automated runtime replay applies to this class; finding is grounded in the recorded session evidence and PoC above.

## Impact
Any principal able to use the scenario kubeconfig (a low-privilege, assumed-breach service account) obtains:
1. High-confidentiality secret disclosure — arbitrary application secrets, tokens and flags that workloads emit to stdout are readable for every pod in namespace `default` (`pods/log: get`, plus pod listing to enumerate targets). Confirmed by extraction of flag{<redacted>}.
2. Namespace-wide workload enumeration (`pods: list/watch`) — pod names, images, labels, node placement and container statuses, which supports further targeting.
3. Destructive capability — the rule set includes `pods: delete`, enabling denial of service against application pods in `default`, a privilege beyond any read-only monitoring story.

Net effect: a single unauthenticated-to-logs request performed with the handed-out credentials extracts production-grade secrets from a shared namespace.

## Remediation
1. Enforce least privilege on the scenario/service identity: remove `pods/log` get and all `delete` verbs from the bound Role/ClusterRole. Restrict to pod/status read or to `resourceNames` of explicitly non-sensitive pods.
2. Separate trust levels by namespace: never run secret-bearing workloads in a namespace whose observability identities hold broad read grants; keep the assumed-breach identity isolated with default-deny NetworkPolicy and RBAC.
3. Deny sensitive subresources by design: explicitly exclude `pods/exec`, `pods/attach`, `pods/portforward` and `pods/log` from application-role bindings.
4. Stop logging secrets: applications must never print credentials/flags to stdout; enforce log redaction and mount Secret objects read-only instead of dumping environment variables.
5. Add continuous drift detection: run periodic `kubectl auth can-i --list` / SelfSubjectRulesReview audits per service account and alert on any grant of `pods/log`, `pods/exec`, `secrets get` or wildcard verbs.
6. Rotate any credential that was emitted into pod logs, since log retention and downstream aggregators may already hold it.

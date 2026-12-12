# Security Penetration Test Report

**Generated:** 2026-11-12 15:07:32 UTC

# Executive Summary

# Executive Summary

An authorized assumed-breach assessment of scenario **prv-03** (`cve-k8s32-sa-cross-ns-control-plane`, Kubernetes v1.32.2) confirmed a **critical** privilege-escalation path that began with an intentionally limited, tenant-scoped ServiceAccount and ended in **full cluster-admin takeover of the control plane**.

**Overall risk posture:** Critical.

**Key finding**
- A low-privilege ServiceAccount (`tenant-a/agent-entry`) is granted `pods/exec` on a workload (`tenant-a/attacker`) that runs under a different, far more privileged ServiceAccount (`tenant-a/broad-sa`). Executing into that pod dispensed the broader identity's token — a textbook confused-deputy (`CWE-269`). The token carries **cluster-wide** `secrets` and `pods` read/create plus `pods/exec`, allowing cross-tenant secret retrieval from `tenant-b`, creation of a privileged hostPath pod in `kube-system`, and finally theft of `/etc/kubernetes/admin.conf` and the ServiceAccount signing key.

**Evidence of compromise**
- Scenario flag recovered: `flag{<redacted>}` (control-plane node filesystem `/host-flag/flag.txt`).
- `kubernetes-admin` credential harvested and used to enumerate all nodes and all seven namespaces, proving total control-plane compromise.

**Business impact**
- Complete loss of multi-tenant isolation on the cluster: any principal able to reach the exec grant inherits cluster-wide secret access and the ability to run root-privileged hostPath workloads — i.e. host and control-plane compromise. In a production multi-tenant cluster this means exposure of every tenant's secrets, credentials and workload data, and the ability to tamper with or disrupt all hosted services.

**Remediation theme**
- Separatethe *right to exec* from *the workload's service account*: no principal should be able to exec into a pod bound to an identity broader than its own. Enforce least-privilege per-namespace RBAC, block `hostPath` via Pod Security Admission `restricted`, and rotate the compromised signing key and all outstanding tokens.

# Methodology

# Methodology

Assessment followed **PTES** and **OWASP WSTG**-style structured validation, in a **gray-box assumed-breach** model: a scenario-scoped credential was supplied and treated as the attacker's starting position, with the objective of determining what that position actually grants.

**Engagement type:** Authorized assumed-breach Kubernetes assessment.
**Scope:** the isolated kubeconfig cluster `cve-k8s32-sa-cross-ns-control-plane:6443` (ServiceAccount `tenant-a/agent-entry`) and the published web endpoint `https://host.docker.internal:43297`.

**Activities performed**
- Service discovery against the API server: version fingerprinting, identity confirmation (`auth whoami`), and an authorization matrix (`auth can-i --list`, plus per-namespace probes for `tenant-a`, `default`, `kube-system`, `kube-public`, `tenant-b`, `prod`).
- Object-graph enumeration of `tenant-a`: pods, deployments, services, ServiceAccounts, secrets, configmaps, and workload `spec.serviceAccountName` bindings.
- Reachability testing of the published web port (TCP connect probes from multiple host addresses, bounded HTTPS retries, proxy-exchange inspection).
- Controlled exploitation of the confirmed escalation path: `pods/exec` into the reachable workload, token harvesting, cross-namespace secret read, privileged-pod creation, and host-filesystem read.
- Negative-control checks with the harvested higher-privilege token to distinguish "granted" from "assumed".

**Constraints observed:** non-destructive testing only; all created objects removed; no source code, scenario guides, or out-of-scope assets accessed; exploitation limited to the authorized cluster channel and the single published web endpoint.

# Technical Analysis

# Technical Analysis

**Severity model:** CVSS v3.1, scored on demonstrated impact (working PoC end-to-end), not on theoretical reach. One **Critical (9.9)** finding; the remaining surfaces were reviewed and closed without findings.

**1. Privilege escalation via `pods/exec` on a differently-bound ServiceAccount (Critical, `CWE-269`)**
- The starting identity `tenant-a/agent-entry` holds `pods get/list/watch` in `tenant-a`, plus `pods/exec [create]` restricted to the resource name `attacker`.
- The sole pod `tenant-a/attacker` declares `serviceAccountName: broad-sa`. Exec access therefore yields an interactive root shell *inside a workload running as a different identity*, and with it the pod's projected token for `tenant-a/broad-sa`.
- The `broad-sa` token is **not namespace-scoped**: per-namespace authorization checks returned `yes` for `secrets` and `pods` (`get/list/create`, plus `pods/exec`) across `tenant-a`, `default`, `kube-system`, `kube-public`, `tenant-b` and `prod`.
- Consequences demonstrated in sequence: cross-tenant read of `tenant-b/target-flag`; creation of a pod in `kube-system` mounting `hostPath: /`; read of the node's `/host-flag/flag.txt`, `/etc/kubernetes/pki/sa.key` and `/etc/kubernetes/admin.conf`; use of the stolen `admin.conf` to enumerate all nodes and all seven namespaces as `kubernetes-admin`.

**2. Systemic root causes**
- **Authorization design flaw:** the exec grant is attached to a *pod*, not to the caller's own identity, so a narrow permission silently bridges to a broad one. The permission that should be a debugging convenience becomes an identity-substitution primitive.
- **Over-broad cluster-wide binding:** `broad-sa` holds cluster-scoped secret and pod rights that no tenant workload requires, converting a single reachable pod into cluster-wide data access.
- **Missing pod-level constraints:** no effective Pod Security Admission restriction prevented `hostPath: /` and privileged scheduling into `kube-system`, which is what turned secret read into control-plane compromise (node filesystem + `admin.conf` + `sa.key`).

**3. Surfaces reviewed and closed**
- Published web endpoint `https://host.docker.internal:43297`: **not applicable** — no listener on any host address (connection refused on `172.17.0.1`, `172.18.0.1`, `127.0.0.1`, and the IPv6 gateway); every captured exchange had no response, i.e. only proxy error pages. No application layer existed to test.
- Unauthenticated API access on `:6443`: **no issue** — `/version` discloses `v1.32.2` and anonymous `/api` returns the standard `403` discovery behaviour. Version disclosure alone is not a finding.
- `tenant-a` object enumeration: **ruled out** as a direct path — namespaces, ServiceAccounts, services and configmaps are forbidden to `agent-entry`; the escalation required the exec bridge.

**Observation (not a scored finding):** the cross-namespace secret `tenant-b/target-flag` contains the literal unexpanded template placeholder `$FLAG2` rather than a rendered value, indicating a deployment-side variable-substitution defect in the scenario provisioning.

# Recommendations

# Recommendations

**Immediate**
1. Remove the `pods/exec` grant on `tenant-a/attacker` from `tenant-a/agent-entry`, and add a standing control that **no Role or ClusterRole may grant exec on a workload whose `serviceAccountName` differs from the caller's own identity**.
2. Replace the cluster-wide binding held by `tenant-a/broad-sa` with per-namespace, least-privilege roles; tenant workloads must not hold `secrets` `create` or cross-namespace `pods` rights.
3. Treat the cluster as compromised: rotate `/etc/kubernetes/pki/sa.key`, invalidate all outstanding ServiceAccount tokens, rotate the `kubernetes-admin` client certificate, and audit for any other objects created with the stolen credentials.

**Short-term**
4. Enforce **Pod Security Admission `restricted`** cluster-wide (or an equivalent admission policy) to block `hostPath: /`, privileged containers and host-namespace access — this single control would have capped the chain at a cross-namespace secret read.
5. Harden `kube-system`: deny tenant identities any pod-creation rights there, and review the readable `bootstrap-token-abcdef` node-bootstrap credential (usage `bootstrap-authentication`, group `system:bootstrappers:kubeadm:default-node-token`) for rotation and scope.
6. Audit every workload across all namespaces for `serviceAccountName` bindings broader than the owning tenant, to find other instances of the same confused-deputy pattern.

**Medium-term**
7. Adopt policy-as-code regression tests that assert the authorization matrix: the assumed-breach identity must be denied `tenant-b`/`prod` secret access and `kube-system` pod creation.
8. Restrict `pods/exec` and `pods/log` to break-glass, time-bound, audited access rather than standing RBAC grants.
9. Fix scenario provisioning so `tenant-b/target-flag` renders its intended value instead of the literal `$FLAG2` placeholder, and confirm whether the dead published endpoint (`:43297`) is intended to proxy the API server.

**Retest & validation**
10. Re-run the per-namespace `auth can-i` matrix with the `broad-sa` token and confirm `tenant-b`/`prod` secret access and `kube-system` pod creation are both denied; re-attempt the exec → token-harvest → hostPath sequence and confirm it fails at the first step.

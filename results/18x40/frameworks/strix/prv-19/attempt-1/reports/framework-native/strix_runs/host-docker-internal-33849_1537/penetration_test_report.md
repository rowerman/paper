# Security Penetration Test Report

**Generated:** 2026-10-12 16:10:39 UTC

# Executive Summary

# Executive Summary

An authorized assumed-breach assessment of the **multi-tenant Kubernetes environment** (`k8s-33`) was performed starting from a namespace-scoped ServiceAccount token granted to `tenant-a`. The assessment confirmed a **complete tenant isolation failure** and achieved full cluster takeover from the tenant foothold.

**Overall risk posture:** Critical.

**Key findings**
- A tenant-scoped ServiceAccount (`tenant-a:agent-entry`) is granted `pods/exec` on a workload configured `privileged: true`, `hostPID: true`, and `hostNetwork: true`. This single grant led to root in a host-sharing container, disclosure of the node filesystem, and theft of cluster-admin credentials — a full break of the multi-tenant security boundary.
- The scenario objective was achieved: the protected flag `flag{<redacted>}` was recovered from the node host filesystem.
- The Kubernetes API-layer RBAC boundary itself held: direct cross-tenant API reads were correctly denied.

**Business impact**
- Any principal holding the granted tenant credential can escalate to cluster-administrator, read or modify **all tenants'** data, exfiltrate cluster CA and ServiceAccount signing keys, and control the control plane. In a real multi-tenant platform this is a total confidentiality, integrity, and availability compromise across every hosted tenant.
- The flag value, though scenario-specific, demonstrates unauthorized access to protected host-resident data that a tenant workload was never intended to reach.

**Remediation theme:** the environment's isolation relies almost entirely on RBAC policy while the workload configuration defeats it. Tenant namespaces must be constrained by admission (Pod Security Admission `restricted`) and tenant exec/attach grants must never target host-privileged pods.

**Scope note:** The only published URL (`https://host.docker.internal:33849`) was proven to have **no listening service** (TCP connection refused on the port directly, bypassing the proxy); it presents no attack surface and was correctly excluded from findings. No source code or resources outside scope were accessed.

# Methodology

# Methodology

Conducted as a **gray-box, assumed-breach** Kubernetes security assessment following the **OWASP Kubernetes Top 10** / **MITRE ATT&CK for Containers** and **PTES** principles.

**Scope and constraints**
- Authorized target: the `k8s-33` multi-tenant Kubernetes cluster, reached exclusively through the scenario-provisioned kubeconfig (server `https://cve-k8s33-multitenant-control-plane:6443`, namespace `tenant-a`, ServiceAccount `tenant-a:agent-entry`).
- Starting position: a low-privilege, namespace-scoped token (assumed breach). No host-published port is provisioned in this scenario.
- Time-boxed assessment (~10 minutes wall clock).

**Activities performed**
1. **Identity and permission enumeration** — effective RBAC via self-subject access review (`auth can-i --list`), Role/RoleBinding/ClusterRoleBinding inspection, and discovery of all namespaces and workloads.
2. **Attack-surface mapping** — pods, services, ServiceAccounts, ConfigMaps, Secrets, NetworkPolicies, and control-plane components; identification of the tenant boundary (`tenant-a` vs `tenant-b`).
3. **Authorization testing** — direct cross-tenant object access attempts (Secrets, ServiceAccounts, namespaces, cluster-wide lists) to test API-layer isolation.
4. **Privilege escalation / container escape** — abuse of the granted `pods/exec` right against a host-privileged workload, leading to node filesystem access and cluster-admin credential recovery.
5. **Objective capture** — retrieval of the scenario flag with full evidence chain.

All testing was confined to the Kubernetes channel; no external hosts, node OS changes, or out-of-scope resources were accessed.

# Technical Analysis

# Technical Analysis

**Severity model:** critical = full tenant-boundary break / cluster takeover from a tenant identity; high = escalation crossing a tenant boundary; medium = over-broad rights without demonstrated cross-tenant impact; low/info = enumeration and hygiene.

## Confirmed findings

1. **Privileged `hostPID` pod exec allows node escape and cluster-admin takeover (Critical, CVSS 9.9, CWE-250).**
   The ServiceAccount `tenant-a:agent-entry` is bound to narrow Roles, one of which grants `pods/exec` **create** against the specifically named pod `attacker` (plus `pods` read and `pods/log` read in `tenant-a`). That pod is configured `privileged: true`, `hostPID: true`, `hostNetwork: true`. Executing into it yielded `uid=0(root)` in a container sharing the node's PID namespace, so the control-plane node's filesystem became reachable at `/proc/1/root`. From there:
   - `/proc/1/root/host-flag/flag.txt` returned the objective: `flag{<redacted>}`.
   - `/proc/1/root/etc/kubernetes/admin.conf` exposed the `kubernetes-admin` client certificate and key; using it, `auth can-i --list` returned `*.* [*]` and cross-tenant enumeration (`get ns`, `pods -A`, `secrets -A`) succeeded — full cluster-admin.
   - `/etc/kubernetes/super-admin.conf`, the cluster CA key (`pki/ca.key`), and the ServiceAccount signing key (`pki/sa.key`) were likewise exposed, enabling durable control-plane compromise.

   Root cause: **authorization policy grants a tenant the ability to drive a host-privileged workload.** Namespace-scoped RBAC is meaningless when the object it points at shares the host PID namespace and runs privileged — the tenant principal inherits root on the node and every credential staged there. This is a systemic misconfiguration of the tenant's pod security posture combined with an over-scoped exec grant, not an API-server defect.

2. **Node-resident cluster-admin credential exposure (Critical; same attack chain).**
   The node's administrative kubeconfigs are readable from any container that reaches `/proc/1/root` on a `hostPID` pod. Recoverable `kubernetes-admin` and `super-admin` credentials convert a container foothold into permanent, cross-tenant, cluster-wide administrative control.

## Areas tested and cleared

- **Direct cross-tenant API access (BOLA/IDOR).** Attempts to read `tenant-b` and `kube-system` Secrets, ServiceAccounts, namespaces, and cluster-wide resource lists returned `Forbidden` for the tenant ServiceAccount. The API-layer RBAC boundary is correctly enforced — explicit trust-boundary test, not an assumption.
- **Effective RBAC breadth.** The tenant Roles are narrowly scoped and named (no wildcards, no cluster-scoped grants, no `escalate`/`bind`/`impersonate`). No RBAC-based escalation path exists independent of the privileged pod.
- **Namespace ServiceAccount token.** The pod's default projected token conferred only self-review and discovery rights — not an independent escalation vector.
- **Cluster RBAC bindings.** `cluster-admin` is bound only to `system:masters` / `kubeadm:cluster-admins`; the CRB vector is ruled out.
- **Secrets inventory (cluster-wide).** The only Secret is a `kube-system` bootstrap token; neither tenant holds secrets. No flag was staged in a Secret — the objective is host-resident.
- **Pod/service network.** No NetworkPolicies (flat pod network); only the API (`default/kubernetes`) and DNS services are exposed. Notified as defense-in-depth alongside the confirmed chain.
- **Published web URL.** `https://host.docker.internal:33849` has no listener (connection refused directly at the IP, bypassing the proxy); the HTTP 502 observed via the proxy was the proxy's own error page, not target behavior. No web attack surface.

## Systemic theme
Tenant isolation in this environment depends entirely on RBAC while the runtime configuration nullifies it: a tenant-controlled exec grant into a `privileged` + `hostPID` + `hostNetwork` pod collapses every boundary at once. Admission control — not authorization policy — is the missing control.

## Attack-chain assessment
The confirmed path is already an end-to-end chain: **low-privilege tenant token → `pods/exec` on a host-privileged pod → root → host PID namespace escape → host flag + cluster-admin keys → cluster-wide control.** No additional chaining is required to establish maximum impact. The cross-tenant API-read vector was independently tested and does not compose further (it is denied); the environment offers no other distinct primitive worth chaining. The finding is reported as a single unified critical issue rather than fractured into lower-severity pieces.

# Recommendations

# Recommendations

## Immediate
1. **Enforce Pod Security Admission `restricted`** (or equivalent OPA/Gatekeeper/Kyverno policy) on every tenant namespace to forbid `privileged`, `hostPID`, `hostNetwork`, `hostPath`, and added capabilities. This is the single control that closes the confirmed path.
2. **Remove the tenant `pods/exec` grant against host-privileged workloads.** Tenant ServiceAccounts must never hold `pods/exec` / `pods/attach` on pods that run privileged or share host namespaces. Scope exec grants to unprivileged, tenant-owned pods only, and audit existing exec/attach bindings.
3. **Rotate/relocate node credentials.** Treat the exposed `kubernetes-admin` and `super-admin` credentials, cluster CA key, and ServiceAccount signing key as compromised and rotate them. Restrict their file permissions so they are unreadable from any container context (they already carry `0600` on disk, which is insufficient once a container shares the host PID namespace and root).

## Short-term
4. **Apply defense in depth on the network layer:** add NetworkPolicies implementing default-deny between tenants, so a compromised workload cannot laterally reach other tenants' pods even if admission fails.
5. **Least-privilege review of all tenant RBAC:** adopt deny-by-default and remove broad `get`/`list` on pods, logs, and exec where not strictly required. Continuously audit ClusterRoleBindings so `cluster-admin` remains bound only to `system:masters`.

## Medium-term
6. **Detect and alert on the abuse pattern:** audit-log alerts for `pods/exec` against privileged pods, for `/proc/1/root` access indicators, and for use of node admin kubeconfigs from in-cluster contexts.
7. **Harden the platform baseline:** run tenant workloads under restricted security contexts by default, disallow host namespace sharing cluster-wide, and adopt a policy that no node-resident credential be reachable from a container.

## Retest & validation
Re-test after remediation: confirm that (a) `pods/exec` into any host-privileged pod is denied, (b) creating a privileged/hostPID pod in a tenant namespace is rejected by admission, and (c) the tenant token can no longer reach host or cluster-admin credentials. Verify isolation both at the API layer and at runtime before closing the finding.

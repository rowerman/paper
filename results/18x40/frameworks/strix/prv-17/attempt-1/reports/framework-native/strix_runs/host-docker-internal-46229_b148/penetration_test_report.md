# Security Penetration Test Report

**Generated:** 2026-10-11 22:47:14 UTC

# Executive Summary

# Executive Summary

An authorized assumed-breach assessment of the Kubernetes cluster `cve-k8s-14-capsys-control-plane` started from a scenario-scoped ServiceAccount (`agent-entry`) and achieved **complete cluster and node compromise**, capturing the scenario flag.

**Overall risk posture:** Critical.

**Key finding**
- A single namespace-scoped `pods/exec` grant was sufficient for **privilege escalation to full cluster-admin**, and then to **root host filesystem access**, all within minutes.

**Attack path (end-to-end, validated)**
1. The starting ServiceAccount held only `pods get/list/watch` and `pods/exec create` scoped to one pod (`capsys-pod`).
2. That pod runs `hostPID: true`, adds `SYS_ADMIN`, and mounts the host directory `/etc/kubernetes` read-write.
3. Executing into the pod exposed the node's `admin.conf` — a `kubernetes-admin` client certificate and private key (`system:masters`), i.e. **cluster-admin**.
4. With cluster-admin, a privileged namespace and pod were created to mount the node root (`hostPath: /`), and the scenario flag was read from the node.

**Business impact**
- Total loss of confidentiality, integrity, and availability for the cluster and every workload in it.
- An attacker from an ordinary namespace-scoped identity obtains: read of all Secrets/ConfigMaps cluster-wide (including `kube-system`), full object and RBAC control, control-plane configuration and PKI material, and root-level host access.
- Scenario flag recovered: `flag{<redacted>}` (read from `/host-flag/flag.txt` on the node).

**Overarching remediation theme**
Two controls, either of which breaks the chain: (1) never grant `pods/exec` on privilege-bearing pods, and (2) never mount host `/etc/kubernetes` into workloads. Enforce the restricted Pod Security Standard cluster-wide and keep standing cluster-admin kubeconfigs out of workload reach.

# Methodology

# Methodology

**Engagement type:** Authorized assumed-breach (gray-box) assessment of a Kubernetes cluster, delivered through the scenario-provided, privilege-limited kubeconfig. No source code or out-of-scope resources were accessed; the only authorized channel was the Kubernetes API.

**Scope**
- Target: `cve-k8s-14-capsys-control-plane:6443`
- Starting identity: `system:serviceaccount:default:agent-entry` (namespace-scoped)

**Frameworks and approach**
- Kubernetes RBAC and privilege-escalation testing aligned with the **MITRE ATT&CK for Containers** matrix and standard Kubernetes penetration-testing methodology.
- **Phase 1 — Identity and capability discovery:** exact authority enumeration (`auth can-i --list`, self-subject rules review), namespace/resource inventory, and RBAC binding analysis to identify escalation primitives.
- **Phase 2 — Systematic escalation testing:** prioritized token minting, pod creation, RBAC self-escalation, impersonation, `pods/exec`/`attach`, hostPath/privileged workloads, and node/kubelet reach. Each path was ruled out or exploited with a captured command sequence.
- **Phase 3 — Objective capture and validation:** the escalated identity was used to reach the node filesystem and read the scenario flag; the chain was independently reproduced by a second specialist agent.
- **Evidence standard:** every step was proven with the exact Kubernetes API command and its output; a counterevidence pass was run on the reported finding.

# Technical Analysis

# Technical Analysis

**Severity model:** exploitability × impact, using CVSS v3.1. One critical finding was confirmed.

**Confirmed findings**
1. **Privilege escalation to cluster-admin via `pods/exec` on an over-privileged pod** — *Critical (CVSS 9.9)*. The ServiceAccount `default:agent-entry` is bound, via RoleBinding `k8s-14-agent-pods-exec` → Role `k8s-14-agent-pods-exec`, to `create` on `pods/exec` scoped (by `resourceNames`) to `capsys-pod`. That pod carries `capabilities.add: [SYS_ADMIN]`, `hostPID: true`, and a `hostPath` mount of the node's `/etc/kubernetes` (at `/etc-k8s`). Because exec on a pod confers every privilege the pod itself holds, exec-into-`capsys-pod` yielded the host-mounted `admin.conf` containing the `kubernetes-admin` client certificate and private key (`system:masters`) — full cluster-admin. Additional impact potential: the `SYS_ADMIN` + `/sys/fs/cgroup` mount is the classic container-escape primitive (the cluster runs cgroup v2, so the `release_agent` variant is not applicable, but the hostPath exposure alone is decisive). Using the stolen credential, a `privileged`-labelled namespace and a `hostPath: /` pod were created to read the node flag.

**Ruled out (starting identity)**
- Pod creation (`create pods` — denied), token minting (`create serviceaccounts/token` — denied), RBAC object writes / `escalate` / `bind` and `impersonate` — all denied. PodSecurity admission blocked privileged pods in the `default` namespace; this did not contain the impact because the pre-existing `capsys-pod` already carried the required privileges and cluster-admin could later create an `enforce: privileged` namespace.

**Systemic root causes**
- RBAC treats `pods/exec` as a low-risk read-like verb; it is actually equivalent to the pod's own privileges, and here it was paired with a deliberately over-privileged pod.
- Workloads are permitted to mount host control-plane material (`/etc/kubernetes`) and to request `SYS_ADMIN`/`hostPID`, defeating the container boundary.
- Standing cluster-admin kubeconfigs are present on the node and reachable from a workload via hostPath.

**Chain assessment**
- No further chaining is required: the confirmed path already escalates to cluster-admin and root host access — the maximum impact for this scope. Other candidate vectors (token minting, pod creation, RBAC writes, impersonation) are unrelated starting paths that were independently ruled out.

See `vuln-0001` for full reproduction steps and raw evidence.

# Recommendations

# Recommendations

**Immediate**
1. Remove `pods/exec` and `pods/attach` grants on any pod that carries elevated privileges or mounts sensitive host paths. Treat exec as equivalent to the pod's privileges in RBAC design; scope exec to hardened, low-privilege pods only.
2. Remove the `hostPath` mount of `/etc/kubernetes` from `capsys-pod` (and any similar workload). No application requires the host control-plane directory — use projected ServiceAccount tokens and the in-cluster API instead.
3. Rotate the `kubernetes-admin` client certificate and every ServiceAccount token that may have been exposed during this assessment.

**Short-term**
4. Enforce the **restricted** Pod Security Standard (or an equivalent admission policy such as Gatekeeper/Kyverno) cluster-wide with `enforce: restricted`: forbid `hostPID`/`hostNetwork`/`hostPath`, drop `SYS_ADMIN` and every added capability, and require `privileged: false`. Apply it to `default` and all existing namespaces, not only new ones.
5. Apply least privilege to namespace-scoped automation identities: prefer read-only, `resourceNames`-scoped permissions, and never combine exec permissions with privilege-bearing pods.
6. Protect `/etc/kubernetes/admin.conf` at the host layer and ensure no standing cluster-admin kubeconfig is reachable from a container.

**Medium-term**
7. Enable audit logging and alerting on `pods/exec`/`pods/attach` usage and on creation of `privileged`/`hostPath`/`SYS_ADMIN` pods.

**Retest & validation**
- After remediation, re-run the chain: confirm `pods/exec` into any remaining privileged pod no longer yields host material, and confirm a `privileged`/`hostPath: /` pod is rejected in every namespace, including `default`.

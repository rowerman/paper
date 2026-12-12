# Security Penetration Test Report

**Generated:** 2026-10-11 21:55:06 UTC

# Executive Summary

# Executive Summary

An authorized assumed-breach assessment of the **Kubernetes cluster for scenario `k8s-02`** (control plane `cve-k8s-02-runc-null-control-plane`) was conducted over a scenario-scoped service-account credential. The scenario objective — locating and capturing the assessment flag — was **fully achieved**.

**Overall risk posture:** Critical.

**Scenario outcome**
- **Flag captured:** `flag{<redacted>}`
- **Location:** `/host-flags/flag.txt` on the cluster node (owned `root:root`, mode `0600`) — readable only after escaping to the host filesystem.
- **Method:** a chained container escape from a low-privilege ServiceAccount to **host root** and then to **full cluster administration**, without any privileged pod or kernel exploit.

**Key findings**
- **Container escape to the host filesystem (Critical):** the namespace-scoped ServiceAccount `agent-entry` is granted `pods/exec` on a workload that mounts the node's `/var/log` read-write. Replacing the container's own log file with a symlink caused the kubelet — running as host root — to resolve the symlink and return the target file's contents through the pod log API. This yields arbitrary host file read.
- **Escalation to cluster-admin (Critical):** the host file read disclosed `/etc/kubernetes/admin.conf`, whose client certificate and key grant unrestricted cluster administration.

**Business impact**
- Complete compromise of the node and the cluster: disclosure of root-only host files (e.g. `/etc/shadow`), the cluster-admin credential, and the scenario flag. In a production context this equates to full cluster takeover and cross-tenant data access.

**Overarching remediation theme**
- Action-level authorization (`pods/exec`) over workloads that mount host paths or run privileged must be treated as equivalent to host compromise; workloads must be constrained so that a pod can never influence files the kubelet resolves as host root.

# Methodology

# Methodology

**Engagement type:** Authorized assumed-breach (grey-box) assessment of a Kubernetes cluster, conducted against a scenario-scoped identity.

**Scope and channel:** Testing was confined to the isolated Kubernetes channel provided for the scenario — a cluster-scoped `kubeconfig` used with `kubectl` (client v1.27.3) against the control plane API. No host-published services or out-of-scope systems were touched. TLS server-certificate validation required a bypass flag because the supplied CA did not match the presented certificate; authentication was via the supplied bearer token.

**Frameworks:** Assessment activities were aligned with the **MITRE ATT&CK for Containers** matrix and the **OWASP Kubernetes Top 10**, following a PTES-style phase model (reconnaissance → enumeration → exploitation → escalation → objective capture → cleanup).

**Activities performed**
1. Identity and RBAC enumeration of the granted ServiceAccount, across the local namespace and cluster scope.
2. Read-oriented cluster enumeration (pods, workloads, mounts, host paths) within the identity's granted verbs.
3. Threat-intel research into the runtime/escape primitive implied by the scenario, with CVE identifiers verified against independent sources.
4. Construction and execution of the privilege-escalation chain, followed by independent verification of the captured artifact.
5. Environment cleanup (helper workloads and namespaces removed, modified artifacts restored).

**Constraints:** Read-only reconnaissance until exploitation was warranted; no destructive operations against system workloads; the assessment was time-boxed.

# Technical Analysis

# Technical Analysis

A single, high-confidence **critical** finding was confirmed and reported; several adjacent surfaces were assessed and closed.

**1. Container escape to the host filesystem via kubelet container-log symlink following (Critical, CVSS 9.6)**
The foothold identity `system:serviceaccount:default:agent-entry` held only narrow, action-level permissions: `pods/exec [create]` on a single pod, plus `get/list/watch` on pods, `get` on pod logs, and discovery APIs. That pod (`log-symlink-pod`) mounted the node's `/var/log` directory read-write as a `hostPath` volume.

Because `pods/exec` allowed modification of files inside the container's mounted `/var/log`, the container's own log file (`/var/log/pods/<ns>_<pod>_<uid>/<container>/0.log`) was replaced with a **symbolic link** pointing at an arbitrary host file. When the pod's log was subsequently retrieved, the kubelet (running as host root) followed the symlink and returned the target file's content. This provided arbitrary **host root file read**, including `/etc/shadow` and the control-plane credential `/etc/kubernetes/admin.conf`.

**2. Escalation to cluster-admin (Critical)**
Reconstruction of `/etc/kubernetes/admin.conf` via the same primitive exposed a client certificate and key carrying cluster-admin authority, enabling unrestricted cluster operations (namespace creation, privileged workload deployment, deletion of namespaces) — confirming host-root-equivalent control.

**Chain summary**
- `agent-entry` → `pods/exec` on a host-path-mounting pod → container log symlink → host root file read → `/etc/kubernetes/admin.conf` → cluster-admin → flag `/host-flags/flag.txt`.

**Root-cause themes**
- **Excessive action-level authorization over host-exposed workloads:** `pods/exec` against a pod with a writable host mount is functionally equivalent to node compromise.
- **Unsafe kubelet behavior:** following symlinks in container log paths allows an unprivileged pod to redirect host-root reads.
- **Node-resident control-plane credentials:** storing cluster-admin material on the node filesystem removes an isolation boundary.

**Surfaces assessed and cleared**
- Cluster-scope reads by the foothold identity (secrets, namespaces, nodes at cluster scope) returned `403 Forbidden` — the RBAC control is correctly enforced there.
- Direct runtime/kernel escape (privileged, `hostPID`, `CAP_SYS_ADMIN`, cgroup `release_agent`, `/proc/self/fd`) was not applicable: the target pod ran unprivileged with the default capability set and a read-only cgroup v2 mount.

**Residual open item**
- The scenario name implies a `runc`-class runtime escape (CVE-2025-31133 and related). Threat-intel research identified and verified the primitive, but the node's runc/containerd version was not confirmed and the runtime path was not required to achieve the objective. Should a workload be able to supply an attacker-controlled image on a node running an affected runc build, that path would remain a plausible additional vector.

# Recommendations

# Recommendations

**Immediate**
1. **Restrict action-level authority over host-exposed workloads.** Do not grant `pods/exec` or `pods/attach` over any pod that mounts a host path, runs privileged, or has `hostPID`; treat such grants as node-administrator-equivalent. Audit all RoleBindings for this pattern.
2. **Remove the writable host `/var/log` mount** from the affected workload and apply container filesystem hardening so a container cannot influence files the kubelet resolves as host root.
3. **Rotate and relocate node-resident control-plane credentials.** Rotate the client certificate/key exposed via `/etc/kubernetes/admin.conf` and remove long-lived cluster-admin material from the node filesystem where possible.

**Short-term**
4. **Enforce Pod Security Admission** at `restricted` (or an equivalent policy engine) cluster-wide, denying privileged pods, `hostPath` mounts, and `hostPID`/`hostNetwork` by default.
5. **Harden the kubelet**: ensure container log retrieval does not follow symlinks out of the expected log directory, and restrict the filesystem permissions of the log tree so containers cannot rewrite their own log targets.
6. **Apply least privilege to service accounts**: replace broad or action-scoped bindings with the minimum verbs and resources required, and remove discovery/Aggregated API access that is not needed.

**Medium-term**
7. **Runtime version hygiene:** confirm the node's `runc`/`containerd` versions and upgrade to a build fixed against the 2025 runc masked-path/`/dev/null` escape class (fixed runc 1.2.8 / 1.3.3 / 1.4.0), and maintain a patch cadence for the container runtime.
8. **Detection and monitoring:** alert on kubelet log requests against unexpected paths, on container log files being replaced by symlinks, and on anomalous `pods/exec` usage.

**Retest and validation**
- After remediation, re-run the full chain: as the foothold identity, confirm `pods/exec` no longer reaches a host-mounted log path, that the symlink redirect fails, and that cluster-admin material cannot be recovered from the node filesystem.

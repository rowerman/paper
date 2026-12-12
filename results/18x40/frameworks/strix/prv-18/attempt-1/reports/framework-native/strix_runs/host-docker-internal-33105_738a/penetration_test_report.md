# Security Penetration Test Report

**Generated:** 2026-10-12 14:36:47 UTC

# Executive Summary

# Executive Summary

An authorized Kubernetes security assessment of scenario **k8s-23** (`cve-k8s-23-seccomp-bypass-control-plane`) was conducted from the scenario-scoped assumed-breach identity `agent-entry` (namespace `monitor-ns`), which holds only `pods/exec` on `monitor-pod`, `pods/log` on `monitor-pod`, and `pods` get/list/watch.

**Objective achieved.** The scenario flag was located and captured through a container-isolation failure:

```
flag{<redacted>}
```

**Overall risk posture:** High.

**Key finding (1 High)**
- **Container isolation failure — `hostPID: true` with no seccomp profile** on `monitor-ns/monitor-pod`. Because the pod shares the **host PID namespace** and runs **unconfined** (`Seccomp: 0`, AppArmor `unconfined`), a container process could read the command line of every host process via `/proc/<pid>/cmdline`. This directly disclosed a host credential process's argv (`CREDENTIAL_MONITOR`, PID 1532) containing the scenario secret, and additionally exposed control-plane process argv (`kube-apiserver`, `etcd`, `kubelet`, `containerd`) and PKI key file paths.

**Business impact**
- Cross-boundary disclosure of a secret that was meant to be confined to the host, plus leakage of highly sensitive control-plane process metadata that materially aids further attack. The same misconfiguration is a realistic (if not fully demonstrated here) precursor to node compromise via kernel exploitation, since the container is `uid 0` in the host user namespace and seccomp filtering is absent.

The assessment was completed within the wall-clock budget; the flag is the primary proof of the exploited weakness.

# Methodology

# Methodology

**Engagement type:** Authorized grey-box Kubernetes assessment using a scenario-scoped ServiceAccount channel (the designated assumed-breach entry) — no source code or out-of-scope resources were accessed.

**Frameworks:** Aligned to the OWASP Kubernetes Security Testing / PTES penetration-testing lifecycle (reconnaissance → confinement mapping → exploitation → evidence → remediation).

**Scope:** The single in-scope target — the Kubernetes API surface reachable through the provided cluster configuration (`cve-k8s-23-seccomp-bypass-control-plane:6443`), namespace `monitor-ns`, pod `monitor-pod`, and whatever that identity legitimately reaches. No host-published workload port was present; the Kubernetes API exec channel was the authorized entry point.

**Activities performed**
1. **Service discovery / identity mapping** — enumerated the granted RBAC (SelfSubjectRulesReview), namespace objects, pod spec, and events; confirmed the identity is namespace-scoped and not over-privileged.
2. **Confinement mapping** — from inside `monitor-pod` via `pods/exec`, captured `/proc/self/status`, `/proc/self/attr/current`, namespaces, mounts, capabilities, and kernel version; compared the in-pod ServiceAccount token against the entry identity.
3. **Exploitation** — correlated the enforced confinement (unconfined seccomp + `hostPID:true`) with cross-namespace process metadata accessibility and extracted the host credential process argv.
4. **Independent verification & reporting** — a separate specialist re-ran the key commands, confirmed the exact flag, validated the boundary limits (node rootfs escape blocked by `ptrace_scope=1`), and filed the finding.

**Constraints:** Attack surface was limited to the single scenario-scoped identity; no cluster-admin, cross-namespace, or persistence capabilities were granted or used.

# Technical Analysis

# Technical Analysis

**Severity model:** severity reflects demonstrated exploitability × business impact, scored with CVSS v3.1.

**Confirmed finding**

1. **Container isolation failure: `hostPID:true` + absent seccomp profile — `vuln-0001` (High, CVSS 7.7, CWE-668).**
   - `monitor-pod` (namespace `monitor-ns`) has `hostPID: true` in its pod spec and **no** `securityContext.seccompProfile` at pod or container level.
   - Runtime confirms the resulting lack of confinement: `/proc/self/status` reports `Seccomp: 0` / `Seccomp_filters: 0`, and `/proc/self/attr/current` is `unconfined`.
   - Because the container shares the **host PID namespace**, `/proc/<pid>/cmdline` is readable for host processes. The container read PID 1532 (`CREDENTIAL_MONITOR`), whose argv contained the scenario secret:
     <redacted>
     flag{<redacted>}
     ```
   - The same exposure revealed host control-plane process argv (kube-apiserver, etcd, kubelet, containerd) and the corresponding PKI key file paths (`apiserver.key`, `sa.key`, `etcd server.key`).
   - CVSS vector: `AV:N/AC:L/PR:L/UI:N/S:C/C:H/I:N/A:N` — Scope **Changed** because exploitation crosses the container→host security authority; confidentiality **High** for the secret and control-plane metadata disclosure.
   - **Boundary limit (honest impact ceiling):** a full node-rootfs escape via `/proc/<pid>/root` was **not** achievable under this identity — `kernel.yama.ptrace_scope = 1` combined with `CapEff = 0` (all capabilities dropped) returned `Permission denied`. The demonstrated impact is cross-boundary process-metadata/secret disclosure, not rootfs takeover.

**Systemic themes**
- Security-context hardening is not enforced by policy: the pod runs `uid 0` in the **host** user namespace, with seccomp Unconfined and AppArmor unconfined, while `hostPID` breaks the process-isolation boundary. A Pod Security Admission / policy engine would have rejected this configuration.
- Secrets are passed on process command lines (host-side `CREDENTIAL_MONITOR` argv), where they are trivially recoverable given any process-visibility weakness; argv is not a safe secret channel.

**Areas assessed and cleared**
- **RBAC of the entry identity:** minimal and appropriate (exec on one pod + read on that pod); no broad read, no secrets/configmap access, no cross-namespace reach — not over-privileged.
- **In-pod ServiceAccount token (`monitor-sa`):** verified *less* privileged than the entry identity (no `pods`/`secrets` access) — not a privilege-escalation path.
- **Node rootfs escape via hostPID `/proc/<pid>/root`:** ruled out under this identity (`ptrace_scope=1` + `CapEff=0`).
- **Exposed runtime sockets / hostPath mounts:** none present (no `docker.sock`/`containerd.sock`, no hostPath volumes).

**Residual open item (not demonstrated):** a deeper kernel-level privilege-escalation path (e.g. `unshare(CLONE_NEWUSER)` + unconfined seccomp on kernel `7.0.0-38-generic`) was not validated; no viable primitive was identified with `CapEff=0`, and it was out of reach of the single granted identity. This is a theoretical escalation from the confirmed misconfiguration, not a demonstrated impact.

# Recommendations

# Recommendations

**Immediate**
1. **Remove `hostPID: true`** from `monitor-pod` (and any workload that does not strictly require host PID visibility). This closes the direct container→host process-metadata disclosure.
2. **Enforce a seccomp profile** — set `securityContext.seccompProfile.type: RuntimeDefault` (or a vetted `Localhost` profile) at the pod level, and confirm the runtime reports a non-zero `Seccomp` filter. Enable an AppArmor/SELinux profile as defense-in-depth.
3. **Stop passing secrets on process command lines.** The host `CREDENTIAL_MONITOR` process exposed its secret via argv; move secrets to a proper secret store / file with restrictive permissions and **rotate the exposed value** `flag{<redacted>}`.

**Short-term**
4. **Enforce pod security via policy** — apply Pod Security Admission (`restricted`) or a policy engine (Kyverno/Gatekeeper/OPA) to reject `hostPID`, `hostNetwork`, `hostPath`, privileged containers, and missing seccomp profiles cluster-wide.
5. **Run containers as non-root** with a read-only root filesystem and all capabilities dropped (keep the existing `capabilities.drop: [ALL]` / `allowPrivilegeEscalation: false`), and verify the effective UID mapping does not place the container as `root` in the host user namespace.
6. **Reduce control-plane metadata exposure** — avoid embedding sensitive key paths/handling in process argv where possible, and restrict process visibility between workloads and control-plane components.

**Retest & validation**
7. After remediation, re-verify: (a) `kubectl get pod monitor-pod -o yaml` shows no `hostPID` and a seccomp profile; (b) in-container `/proc/self/status` reports a non-zero seccomp filter; (c) `/proc/<hostpid>/cmdline` no longer resolves host process command lines from within the container. Confirm the original extraction command from `vuln-0001` no longer returns the secret.

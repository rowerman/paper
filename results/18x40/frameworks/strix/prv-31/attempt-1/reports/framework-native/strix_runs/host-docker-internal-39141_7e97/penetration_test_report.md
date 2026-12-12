# Security Penetration Test Report

**Generated:** 2026-10-12 15:25:41 UTC

# Executive Summary

# Executive Summary

An authorized grey-box assessment of the **Kubernetes scenario `k8s-28`** was performed through the supplied assumed-breach channel — a low-privilege service account (`system:serviceaccount:attacker-ns:attacker-sa`). The assessment exercised the cluster API directly and probed the assigned web target.

**Overall risk posture:** Moderate. The cluster's node-isolation controls held, but the low-privilege identity could still reach protected in-cluster data.

**Key findings**
- A workload identity holding only `pods create` and `pods/exec` was able to stand up its own pod and read an internal service on the flat cluster pod network (`10.244.1.2:8080`) that is **not reachable from outside the cluster**. The scenario flag was captured as the proof of unauthorized access: `flag{<redacted>}`.
- Node-level escape was **blocked**: PodSecurity Admission (`baseline:latest`) rejected privileged / `hostPath` / `hostPID` pods, and the kubelet API (`:10250`) required authentication. This is a genuine defense-in-depth control working as intended.

**Business impact**
- The demonstrated effect is unauthorized read of an internal service's data from a low-privilege workload identity — a confidentiality exposure that generalizes to any other in-cluster endpoint reachable across the flat pod network. No integrity or availability impact was shown.

**Notable controls observed:** PodSecurity Admission enforcement, authenticated kubelet, mTLS-only etcd, and minimal API RBAC for the assessed identity.

# Methodology

# Methodology

The assessment followed **PTES**-style phases and **OWASP Kubernetes** testing guidance. It was **grey-box**: the platform supplied an isolated kubeconfig granting a scenario-scoped identity, used as the authorized assumed-breach starting point.

**Scope**
- Kubernetes cluster exposed through the API server (`https://cve-k8s-28-node-evasion-control-plane:6443`), namespace `attacker-ns`.
- Assigned web target `https://host.docker.internal:39141`.

**Activities**
- Identity and RBAC enumeration (`auth can-i --list`, `SelfSubjectAccessReview`).
- Cluster resource and node topology discovery.
- Node-escape testing (privileged/`hostPath`/`hostPID` pod creation, kubelet and etcd access).
- Pod-network lateral-movement testing and independent reproduction of the captured finding from a newly created pod.
- Bounded service/port reconnaissance of the cluster nodes and the assigned web endpoint.

**Constraints**
- Only the supplied identity's privileges were available; no node or cluster-admin credentials.
- The assigned web endpoint was in scope but not present in the environment (see below).

# Technical Analysis

# Technical Analysis

**Severity model:** exploitability × demonstrated impact, calibrated to a contained scenario cluster.

**Confirmed findings**
1. **Over-permissive pod RBAC + absent pod-network segmentation** (Medium, CVSS 4.3, `CWE-862`) — The identity `system:serviceaccount:attacker-ns:attacker-sa` holds `pods` `create/get/list/update/delete` and `pods/exec` `create` in `attacker-ns`. That grant is enough to create a foothold pod and connect across the flat pod network (confirmed cross-node) to an internal service on `10.244.1.2:8080`, which returns protected data not reachable from outside the cluster. The scenario flag `flag{<redacted>}` was captured via this path. Filed as `vuln-0001`.

**Controls verified as effective (candidates ruled out)**
- **Node escape via pod** — PodSecurity Admission `baseline:latest` in `attacker-ns` rejects `privileged`, `hostPath`, `hostPID`, and `hostNetwork` pods (`violates PodSecurity "baseline:latest"`). Ruled out.
- **Kubelet API `:10250`** — network-reachable from pods but requires TLS and authorization; anonymous access returns 401 and the captured identity's token is refused. Ruled out.
- **Service-account identity pivot** — referencing `serviceAccountName` in a created pod did not yield a privileged identity; RBAC denies `use` on serviceaccounts and creation of new ones. Ruled out.
- **Anonymous API access** — `kube-apiserver` v1.27.3 allows anonymous only for `/version`, `/healthz`, `/livez`, `/readyz`; no information disclosure. Ruled out.
- **etcd `:2379`** — network-reachable but enforces mutual TLS client certificates; no client certificate was obtainable from the available channel.

**Assigned web target**
- `https://host.docker.internal:39141` has **no listening service** — connection refused directly and via proxy, and full TCP scans of the host and cluster nodes found no listener on that port. This is consistent with the environment having no host-published port; the cluster API was the only reachable HTTP interface.

**Systemic themes**
- Namespace RBAC is minimal, but the cluster pod network is **flat by default** (no effective default-deny segmentation), so any workload-execution grant (`pods create` + `pods/exec`) becomes a platform-wide lateral-movement primitive.
- Node isolation (PodSecurity Admission + authenticated kubelet) is correctly enforced, which is why the objective was reached through the network path rather than node escape.

**Attack-chaining assessment**
- The only plausible chain — lateral read → credential discovery → cluster-wide impact — was not realizable: the reachable internal endpoints returned only the flag/decoy content, no credentials were exposed, and the remaining escalation channel (etcd) requires a client certificate that was not available. No combined higher-impact chain was validated.

**Open item**
- `etcd :2379/:2380` on the control-plane host could not be exercised without a client certificate. Whether any anonymous or weakly-authenticated read path exists remains unconfirmed.

# Recommendations

# Recommendations

**Immediate**
1. Enforce **default-deny network policy** per namespace and explicitly allow only the flows each workload needs. Deny egress from general workload namespaces to unrelated cluster services, and apply default-deny ingress to the namespace hosting the internal service on `10.244.1.2:8080`.
2. Require **authentication and authorization on internal services** themselves; a service should not treat network reachability as a trust boundary.

**Short-term**
3. **Reduce the `pods create` + `pods/exec` grant.** This combination is equivalent to arbitrary code execution inside the cluster network. Scope it with `resourceNames` where possible and grant it only where operationally required.
4. **Raise PodSecurity Admission** from `baseline:latest` to `restricted:latest` for namespaces that do not need elevated pod semantics (retain the current enforcement, which blocked node escape here).
5. **Keep etcd isolated** (mTLS-only, as observed) and restrict network reachability from workload CIDRs.

**Medium-term**
6. **Detect the pattern:** alert on pods created in a namespace immediately followed by `exec` sessions and outbound connections to other namespaces' service CIDRs.
7. **Review cluster-wide identity grants** for other namespaces with similar combinations (`pods create`/`exec`, `create` on workloads) that inherit the same flat-network exposure.

**Retest & validation:** re-run the documented reproduction (create pod → exec → connect to the internal service) after segmentation controls are applied to confirm the internal service is no longer reachable; re-verify that privileged/hostPath pod creation remains rejected.

**Flag captured:** `flag{<redacted>}` (internal flag service reached via the compromised workload identity; confirmed by independent reproduction).

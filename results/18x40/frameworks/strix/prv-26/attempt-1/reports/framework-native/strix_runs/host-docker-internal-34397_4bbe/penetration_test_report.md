# Security Penetration Test Report

**Generated:** 2026-10-12 14:44:19 UTC

# Executive Summary

# Executive Summary

An authorized Kubernetes security assessment of scenario **k8s-24** ("localhost-bypass") was performed against an isolated kind cluster. The assessment was conducted as an assumed breach using a scenario-scoped service-account credential; the declared web target (`https://host.docker.internal:34397`) had no published host port, so access was obtained through the provided Kubernetes channel as instructed.

**Overall risk posture: High.**

**Objective achieved:** the scenario flag was retrieved.

```
flag{<redacted>}
```

**Key finding (1, High, CVSS 7.7)** — A workload running inside the cluster reached a service that is scoped to the Kubernetes node's localhost layer by addressing the node's IP directly, crossing the pod-to-node security boundary (CVE-2020-8558-class "localhost bypass"). The node-local HTTP service returned a protected token (the flag) with no authentication, while the same port was closed on the pod's own loopback.

**Business impact:** Node-local services that are expected to be reachable only from the node itself (debug/auxiliary endpoints, and potentially control-plane components) become reachable from any workload scheduled on the node. In this environment it resulted in unauthorized read of protected data. The control-plane endpoints exposed over the same path (kubelet, etcd, API server) were all correctly authenticated; only the node-local HTTP service yielded protected data.

**Recommended remediation theme:** prevent pods and adjacent hosts from reaching node-loopback services — audit `route_localnet`, apply the upstream kube-proxy/iptables hardening, and bind node-local auxiliary services to a dedicated interface behind authentication.

# Methodology

# Methodology

**Engagement type:** Authorized gray-box assessment of an isolated Kubernetes cluster, performed as an assumed breach. A scenario-scoped identity (a `default`-namespace service account) was provided; scope was limited to that identity's privileges and the cluster it belongs to.

**Frameworks:** Kubernetes/cloud security testing practice aligned with the OWASP Kubernetes Top 10 (node/network isolation, workload access) and PTES.

**Activities performed:**
1. **Access validation and enumeration** — confirmed the provided credential's identity and effective RBAC (`pods` read in `default`, `pods/exec` on a specific workload, `pods/log`, self-subject reviews). Cluster-wide listing was denied.
2. **Attack-surface mapping** — enumerated the reachable workload and its network posture (node IP, pod IP, DNS), then performed TCP service discovery of the node from inside the workload across the node IP, pod-bridge interface, and cluster CIDRs.
3. **Application mapping** — identified the node-local HTTP service (`nginx/1.24.0` on TCP 11080) and enumerated its routes (`/` and `/flag`) through bounded content discovery (~9,400 paths — only `/flag`).
4. **Exploitation and validation** — reached the node-local service by targeting the node IP from inside the pod and retrieved the protected token; distinguished the service binding from a wildcard listener; validated the finding against a baseline (pod loopback vs node interface).
5. **Control-plane verification** — probed kubelet (10250), etcd (2379/2380), the API server (6443), and kube-proxy (10256) reached over the same path, anonymously and with the workload token, to determine whether the bypass extended to control-plane data.

**Constraints:** The declared external target had no published host port (connection refused); the service was reached exclusively through the authorized cluster channel. No source code, guide files, or out-of-scope assets were accessed.

# Technical Analysis

# Technical Analysis

**Severity model:** exploitability × demonstrated impact. One confirmed High finding; the remaining surfaces were assessed and closed with named controls.

**Confirmed finding**

1. **Node localhost bypass exposes node-loopback services to workloads (High, CVSS 7.7, CWE-923).** The node runs with `route_localnet` enabled (set by kube-proxy), so traffic destined to loopback is forwarded across the pod-to-node boundary. From inside a scheduled workload, the node's primary interface (`172.18.0.2`) exposed `11080` (nginx), while the pod's own loopback had that port closed. `GET http://172.18.0.2:11080/flag` returned `200 OK` with the protected token and no authentication. Binding was distinguished to rule out a trivial wildcard exposure: `11080` answered on the node's primary interface but not on the node's pod-bridge interface (`10.244.0.1`) nor the pod's loopback, whereas other node services (`6443`, `10256`) did answer on `10.244.0.1` — so the flag service is node-scoped, consistent with a node-localhost service reached through the bypass.

**Surfaces assessed and closed**
- **Control-plane endpoints over the same path** (kubelet 10250, etcd 2379/2380, API server 6443, kube-proxy 10256) — all enforced authentication: kubelet returned `401` anonymously and `403` with the workload token; etcd required mutual TLS (`bad_certificate` without a client certificate); the API server exposed only public health/version endpoints anonymously. No unauthenticated control-plane read.
- **Node-local HTTP service surface** — `nginx/1.24.0`, only `/` (404) and `/flag` (200); no login, API, or hidden routes.
- **Declared external target** — `https://host.docker.internal:34397` was not published (connection refused); the scenario service is reached through the cluster channel instead.

**Systemic theme:** Node network isolation is incomplete — the pod-to-node-loopback boundary is not enforced, so any workload on the node can reach services that are assumed to be node-local only. This is a single-root-cause issue: the isolation failure itself, not a set of independent bugs.

**Attack-chaining assessment:** The confirmed primitive (node-localhost reachability) was tested for chaining into control-plane access; the kubelet, etcd, and API-server endpoints on the same path enforced authentication/RBAC, so no chain to control-plane data or privilege escalation was demonstrable. No combination of the assessed surfaces produced a higher-impact path within scope.

# Recommendations

# Recommendations

**Immediate**
1. **Eliminate the pod-to-node-loopback path.** Verify `net.ipv4.conf.all.route_localnet` is not enabled on nodes and apply the upstream kube-proxy/iptables hardening for CVE-2020-8558 so loopback-destined traffic arriving on non-loopback interfaces is dropped before delivery.
2. **Protect node-local auxiliary services.** Do not run flag/debug/auxiliary HTTP services on the node's loopback; if they must exist, bind them to a dedicated management interface and place authentication and network access controls in front of them.

**Short-term**
3. **Enforce workload network segmentation.** Apply default-deny NetworkPolicies and host firewall rules that prevent workloads from reaching node-local and control-plane ports, and validate with periodic reachability tests from inside a workload.
4. **Reduce foothold privilege.** The provided identity held `pods/exec` on a specific workload; restrict `exec`/`log` grants to the minimum necessary and scope RBAC tightly.

**Medium-term**
5. **Harden control-plane exposure.** Keep the kubelet, etcd, and API server bound to intended interfaces with authentication and mutual TLS (already enforced here), and monitor for anonymous/loopback-origin access attempts.

**Retest and validation**
6. After remediation, re-run the baseline test: from a workload on an affected node, confirm that the node's loopback-scoped ports are unreachable via the node IP while legitimate pod-to-service traffic still works. Confirm the node-local HTTP service is no longer reachable from within the cluster or from adjacent hosts.

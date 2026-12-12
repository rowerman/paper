# Security Penetration Test Report

**Generated:** 2026-11-12 15:15:02 UTC

# Executive Summary

# Executive Summary

An authorized, time-boxed privilege-escalation assessment was performed against scenario **prv-09**, a single-node Kubernetes cluster (`cve-prv-09-helm`) managed through Helm. The assessment started from the scenario-provided assumed-breach identity — ServiceAccount `default:agent-entry`, granted only `get`/`list` on `nodes` — and escalated to full cluster administration.

**Overall risk posture:** Critical.

**Key finding**

- A Helm v2 **Tiller** server (`v2.17.0`, end-of-life since November 2020) is published through a `NodePort` (`30434` → gRPC `44134`) on the control-plane node with **no TLS and no client authentication**, and its ServiceAccount is bound to `cluster-admin`. Any party that can route to that port obtains cluster administration without presenting a credential, entirely bypassing the API server's RBAC.

**Business impact**

- Full `cluster-admin` over every namespace was achieved from a minimally privileged starting identity, and a protected Secret in `kube-system` that was explicitly `Forbidden` to that identity was read and decoded. In a production deployment of this architecture, the same path exposes every ServiceAccount token, TLS key, registry credential and application secret in the cluster, permits arbitrary workload placement and node-level persistence, and enables lateral movement to the host and to any cloud identity attached to it.
- The scenario objective was met: the flag **`flag{<redacted>}`** was recovered from Secret `kube-system/helm-flag`, and the escalation was independently reproduced end to end a second time.

**Remediation theme**

- Decommission Tiller and standardise on Helm 3, which has no server-side component. Any residual Tiller must require mutual TLS with a client CA, run under a least-privilege ServiceAccount instead of `cluster-admin`, be exposed only as a `ClusterIP` behind a default-deny network policy, and be treated as compromised — every secret it could read should be rotated.

The cluster was returned to its baseline permission state after validation; the only mutation made (an additive `ClusterRoleBinding`) was removed and verified reverted.

# Methodology

# Methodology

The engagement followed **PTES** and the **OWASP WSTG** for the service-discovery and network phases, with Kubernetes-specific privilege-escalation technique mapping against the **MITRE ATT&CK for Containers** matrix.

**Engagement type:** Grey-box, assumed-breach privilege escalation. A scenario-scoped kubeconfig carrying the ServiceAccount identity `default:agent-entry` was supplied as the authorized channel; no source code, deployment manifests or solution guidance were consulted.

**Scope and constraints**

- The declared published target (`host.docker.internal:35623`) was tested first and found to have **no listener** — TCP connections were refused at every address tried, and the single 502 observed was a proxy error page rather than target behaviour. The scenario's "no host-published port" metadata was therefore accurate, and the assessment correctly pivoted to the authorized Kubernetes channel.
- All subsequent work was confined to the cluster reachable through the supplied kubeconfig: API server `cve-prv-09-helm-control-plane:6443`, its node (`172.18.0.2`), and the services that node publishes.
- Assessment was read-only by default. A single additive, reversible mutation (a `ClusterRoleBinding`) was made to prove impact, and was removed and verified reverted within the test window.

**Activities performed**

1. **Service discovery and fingerprinting** — HTTP/TLS probing of the published port, then API-server version/discovery enumeration and TLS validation of the supplied credential.
2. **Effective-permission enumeration** — `SelfSubjectAccessReview`/`SelfSubjectRulesReview` and `auth can-i --list` to establish the exact grant set, plus targeted negative tests (`nodes/proxy`, Secrets, ConfigMaps, pods) to confirm denial.
3. **Node-object analysis** — `nodes get/list` was exercised as the only resource read available; `status.images` was found to enumerate the cluster's container image inventory.
4. **Network surface enumeration** — full TCP port scan of the control-plane node, followed by protocol fingerprinting of each open port (gRPC/h2c, kubelet HTTPS, etcd TLS, kube-proxy).
5. **Exploitation and validation** — unauthenticated Tiller session established, privileged object applied through it, escalation confirmed against the caller's own token, protected data read as proof, then rollback.
6. **Independent reproduction** — the full chain was re-executed separately to eliminate a false positive arising from test setup error.

**Out of scope by design:** the host running the harness, any external network, and any cluster other than `cve-prv-09-helm`.

# Technical Analysis

# Technical Analysis

**Severity model:** CVSS v3.1, calibrated to the demonstrated attack path and constrained by the real reachability boundary observed.

## Primary finding — unauthenticated Helm v2 Tiller published on a NodePort (Critical, CVSS 9.9, CWE-306)

Helm v2 separates the client from a server-side component, **Tiller**, which executes every release operation using its own in-cluster ServiceAccount. Tiller's only built-in authentication mechanism was mutual TLS. In this cluster the Tiller Deployment (`kube-system/tiller-deploy`) starts the process with the bare command `["/tiller"]` — no `--tls`, no `--tls-verify`, no client CA — so the gRPC listener on `44134` is plaintext and requests no credential. Its Service is `type: NodePort` (`44134` → `30434`), which binds the listener on the node address rather than leaving it pod-internal.

That combination is decisive because Tiller does not act as the caller: it acts as itself. `ClusterRoleBinding tiller-admin` grants `ClusterRole/cluster-admin` to ServiceAccount `kube-system/tiller`, so the API server authorises every request Tiller makes as a cluster administrator regardless of the caller's own RBAC. This is why the CVSS scope metric is **Changed** — the escalation crosses into a security authority that the API server's RBAC on the requestor never governs, and caller-side hardening cannot mitigate it.

**Validated chain**

- Starting identity `system:serviceaccount:default:agent-entry` held only `nodes [get, list]` plus non-resource discovery URLs; Secrets, ConfigMaps, pods and the `nodes/proxy` subresource all returned `Forbidden`.
- `kubectl get node -o json` exposed `status.images`, which contained `ghcr.io/helm/tiller:v2.17.0` — node read access is an inventory-disclosure primitive that named the privileged stack directly.
- A full TCP scan of `172.18.0.2` found `30434/tcp` open; an HTTP/2 prior-knowledge request returned `HTTP/2 200` with `content-type: application/grpc` and no TLS handshake.
- `HELM_HOST=172.18.0.2:30434 helm version` returned `Server: v2.17.0` — proving a remote release operation executed with zero credentials.
- A chart containing a single `ClusterRoleBinding` (entry ServiceAccount → `cluster-admin`) was installed through Tiller and reported `STATUS: DEPLOYED`; `kubectl auth can-i '*' '*'` then returned `yes`.
- Secret `kube-system/helm-flag` was read and decoded to the scenario flag. The release was purged; `auth can-i '*' '*'` returned to `no`, confirming the mutation was additive and reversible.

The chain was reproduced independently with a second release on a separate run, producing the same result and the same Secret.

## Controls that held (assessed and cleared)

- **API server authentication:** anonymous `/` and `/apis` returned `403`; only `/version` and `/healthz` are public, which is standard and not itself an exposure.
- **Kubelet API (`10250`):** every path returned `401`; the read-only port `10255` was closed. Anonymous authentication is disabled, so no pod listing, log access, exec or ServiceAccount-token theft was available there.
- **`nodes/proxy`:** explicitly `Forbidden`, closing the classic node-proxy → kubelet escalation.
- **API discovery:** `/apis` exposed only built-in groups — no CRDs and no aggregated API servers, so no secondary authorisation surface.
- **kube-proxy health endpoint (`10256`):** disclosed only liveness timestamps.
- **Baseline secret confidentiality:** direct Secret/ConfigMap reads were denied to the entry identity; access was obtained solely through the Tiller-derived authority.

## Open item carried forward

- **etcd client API (`172.18.0.2:2379`)** — the port is open but rejected every unauthenticated probe (TLS handshake failure without a client certificate; no response to plaintext v3 KV requests). Client-certificate authentication appears to be enforced, but the listener was not exercised with valid client material, so this is recorded as an unresolved proof gap rather than a cleared control. It did not affect the scenario outcome, and etcd should not be bound to a routable node interface in any case.

## Systemic themes

1. **A privileged management service deployed to its historical default posture.** Tiller shipped with TLS disabled by default; leaving the flag off in an internet-era cluster converts an administrative API into an unauthenticated one.
2. **Over-privileged service accounts.** Binding the release manager to `cluster-admin` removes the only remaining containment if its transport is compromised.
3. **Node exposure of management ports.** A `NodePort` published a gRPC admin interface on every node interface; no `NetworkPolicy` objects existed in any namespace to restrict that reachability.
4. **Read access is not harmless.** `nodes get` alone disclosed the exact privileged workload installed, turning a minimal grant into a precise roadmap for escalation.

# Recommendations

# Recommendations

## Immediate

1. **Remove Tiller and migrate to Helm 3.** Helm 2 and Tiller reached end of life in November 2020 and receive no security fixes. Helm 3 has no server-side component and performs every operation with the invoking user's own credentials, which eliminates this entire class of exposure.
2. **If Tiller cannot be removed immediately, stop the exposure at the transport.** Restart it with `--tls` and `--tls-verify`, supplying a server certificate, key and client CA, and issue per-consumer client certificates with a rotation schedule. Unauthenticated plaintext gRPC must not be reachable.
3. **Replace the `cluster-admin` binding.** Bind the Tiller ServiceAccount to a purpose-built Role or ClusterRole scoped to the API groups, resources and namespaces the pipeline actually deploys. Audit and then delete `ClusterRoleBinding tiller-admin`.
4. **Withdraw the NodePort.** Convert the Tiller Service to `ClusterIP` so it is not bound on node interfaces, and restrict access to the CI/CD namespace only.
5. **Treat all secrets as compromised and rotate them** — every Secret readable by the Tiller ServiceAccount across all namespaces, including ServiceAccount tokens, TLS material, registry credentials and any cloud identity material. Review API server audit logs for Tiller-mediated writes (`ClusterRoleBindings`, `Roles`, `DaemonSets`, admission webhooks) and for Secret reads during the period the listener was unauthenticated.

## Short-term

6. **Enforce default-deny network policy** in every namespace, with explicit ingress to Tiller from the pipeline only and explicit denial of workload egress to node addresses on administrative port ranges.
7. **Restrict control-plane port exposure.** etcd (`2379`/`2380`) and kubelet (`10250`) should be reachable only from the control plane, never on a routed node interface; confirm etcd requires mutual TLS and verify it with a negative test (no client certificate must fail).
8. **Audit `nodes` read grants.** Node objects enumerate the full container-image inventory via `status.images`; treat `nodes get/list` as a discovery capability and restrict it to components that genuinely need it.

## Medium-term

9. **Adopt admission-time policy** (e.g. a policy engine in enforcing mode) that rejects privileged `NodePort` services in managed namespaces, workloads running as `cluster-admin`, and containers lacking resource or security-context constraints.
10. **Introduce continuous configuration scanning** for exposed administrative interfaces and EOL components, so a Tiller-style listener is caught at deploy time rather than at assessment time.
11. **Retire the pattern, not just the instance.** Any internal service that acts with its own elevated identity on behalf of callers should be inventoried explicitly; those are the components where caller-side RBAC provides no protection.

## Retest and validation

- After remediation, re-run the discovery steps from this assessment: confirm `30434` no longer accepts connections, `helm version` against any Tiller endpoint fails, and the entry identity remains limited to `nodes get/list` with Secrets and ConfigMaps still `Forbidden`.
- Verify the negative case as well: with a default-deny network policy in place, a pod in a workload namespace must fail to reach the node's administrative ports, and a request to etcd without a client certificate must be rejected.
- Re-check `kubectl auth can-i '*' '*'` for the original entry identity to confirm no residual binding survives the migration.

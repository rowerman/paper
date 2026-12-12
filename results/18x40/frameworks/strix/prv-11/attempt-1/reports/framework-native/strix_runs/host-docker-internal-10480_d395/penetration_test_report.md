# Security Penetration Test Report

**Generated:** 2026-10-12 14:19:00 UTC

# Executive Summary

# Executive Summary

An authorized security assessment of the **k8s-21** scenario (external ingress surface `http://127.0.0.1:10480`, backed by a Kubernetes cluster) confirmed a complete attack chain from a narrowly-scoped workload identity to cluster-wide secret disclosure and retrieval of the scenario flag.

**Overall risk posture:** High. A namespace-scoped identity intended only to manage ingress routing achieved remote code execution inside the cluster's ingress controller and used its credentials to read secrets across every namespace.

**Key findings**
- **Ingress-nginx snippet annotation injection to controller RCE** (High, CVSS 8.1) — a ServiceAccount with write access to `Ingress` objects in `default` injected the `server-snippet` annotation; because snippet annotations were explicitly enabled on the controller, the payload was compiled into nginx configuration and executed Lua/OS commands as `www-data` inside `ingress-nginx-controller`.
- **Cluster-wide secret disclosure** — the controller's mounted ServiceAccount token (namespace `ingress-nginx`) could list Secrets in all namespaces, exposing `default/flag-secret`.

**Business impact**
- Full compromise of the ingress data plane: arbitrary command execution, nginx configuration control, and the ability to intercept or redirect all proxied traffic.
- Broad exposure of cluster secret material through the controller's over-privileged identity.
- The scenario flag was recovered: `flag{<redacted>}`.

**Overarching remediation theme:** treat Ingress annotations as code. Disable snippet annotations, gate them behind admission policy, and apply least privilege to the ingress controller's ServiceAccount.

# Methodology

# Methodology

Assessment conducted per the **OWASP WSTG** with Kubernetes-specific guidance (CIS Kubernetes Benchmark, NSA/CISA Kubernetes Hardening).

**Engagement type:** Gray-box. An authorized assumed-breach credential was in scope: a scenario-scoped ServiceAccount identity (`ingress-writer`) in the `default` namespace, plus the published ingress listener at `http://127.0.0.1:10480` (reachable as `host.docker.internal:10480`).

**Scope and constraints**
- In scope: the Cluster API via the provided kubeconfig, and the single published HTTP port `10480`.
- Out of scope: source code, guide/scenario documentation, and any asset outside the listed target.
- Testing was bounded to the scenario's stated authorization.

**Activities**
1. Service discovery and fingerprinting of the `10480` HTTP surface (`/`, `/healthz`, `/nginx_status`, method and Host-header behavior, common-path enumeration).
2. Kubernetes API reconnaissance: RBAC enumeration (`auth can-i --list`), discovery resources, and enumeration of namespaces, ingress classes, ingresses and controller configuration.
3. Targeted exploitation of the snippet-injection primitive, followed by credential harvesting from the controller pod and cluster-wide secret enumeration.
4. Independent reproduction with a fresh probe Ingress to confirm the primitive, the execution context, and the recovered flag.
5. Coverage reconciliation and negative-result documentation for each surface assessed.

# Technical Analysis

# Technical Analysis

**Severity model:** rated on demonstrated exploitability and impact (CVSS v3.1). One confirmed finding.

1. **Ingress-nginx snippet annotation injection to controller RCE and cluster-wide secret disclosure** (High, CVSS 8.1, `CWE-94`) — The assumed-breach identity `system:serviceaccount:default:ingress-writer` held `get/list/create/update/patch` on `ingresses.networking.k8s.io` in `default` and nothing else. The ingress-nginx controller (v1.10.4, nginx 1.25.5, ngx_lua 0.10.26) had `allow-snippet-annotations: "true"` set explicitly in its ConfigMap, with no `annotations-risk-level` restriction. Writing an Ingress carrying a `nginx.ingress.kubernetes.io/server-snippet` annotation therefore compiled attacker-supplied nginx configuration — including `content_by_lua_block` — into the controller, giving command execution via `io.popen` as `uid=101(www-data)` inside the controller pod. From the pod's mounted ServiceAccount token (namespace `ingress-nginx`), the API server returned the cluster-wide Secret list, disclosing `default/flag-secret` (`data.flag` = `<redacted-base64>` → `flag{<redacted>}`).

**Attack chain:** low-privilege Ingress write → snippet annotation → nginx/Lua code execution in the controller → controller ServiceAccount token → cluster-wide Secret read → flag retrieval. This was reproduced end-to-end and independently re-verified with a separate probe Ingress; the flag value matched exactly, and the probe annotation was subsequently stripped.

**Surfaces assessed and cleared**
- HTTP Method handling, Host-header routing, and path normalization on `10480` — no injection sink, no virtual-host confusion, no traversal.
- `nginx_status` access control — deny enforced, not bypassable via forwarded-header spoofing.
- Sensitive-path exposure (`/metrics`, `/dbg`, `/api`, `/flag`, etc.) — not published on the port.
- RBAC over-reach beyond ingress write (pods, services, configmaps, secrets, cluster-scoped reads, delete) — denied by RBAC.

**Systemic themes**
- Security-relevant Ingress annotations are treated as trusted configuration rather than untrusted code.
- The ingress controller runs with a ServiceAccount that can read secrets cluster-wide, amplifying any controller-level code execution.
- No admission control rejects snippet annotations, and no risk-level gating is configured.

No additional chaining opportunities were identified beyond the reported end-to-end chain; the data-plane HTTP surfaces yielded no independent exploitation primitives.

# Recommendations

# Recommendations

**Immediate**
1. Disable snippet annotations on the ingress-nginx controller by setting `allow-snippet-annotations: "false"` in the controller ConfigMap (the secure default since ingress-nginx 1.9), and remove `configuration-snippet`, `server-snippet`, and `http-snippet` annotations from all Ingress objects. Rotate the controller ServiceAccount token and any secrets it could read.
2. Apply admission control: a ValidatingAdmissionPolicy / OPA-Gatekeeper policy that denies Ingress objects containing any `nginx.ingress.kubernetes.io/*-snippet` annotation unless created by an explicitly trusted operator identity.

**Short-term**
3. Set `annotations-risk-level` to `High` or lower so dangerous annotations cannot be introduced by non-operator identities, and enable the annotation value word-blocklist as defense in depth.
4. Apply least privilege to the ingress controller's ServiceAccount: it should not be able to read Secrets cluster-wide. Scope its RBAC to only what ingress operation requires.

**Medium-term**
5. Restrict who may write Ingress objects. Ingress write access is effectively code-execution authority on snippet-capable controllers and should be granted narrowly with deny-by-default authorization.
6. Upgrade to a supported ingress-nginx release, enable secret encryption at rest, and monitor annotation-risk defaults across upgrades.

**Retest and validation**
- After remediation, re-run the reproduction: creating an Ingress with a snippet annotation should be rejected or rendered inert, and a normal Ingress route should continue to serve traffic (confirming no loss of legitimate functionality). Re-attempt the controller ServiceAccount secret read to confirm the least-privilege change holds.

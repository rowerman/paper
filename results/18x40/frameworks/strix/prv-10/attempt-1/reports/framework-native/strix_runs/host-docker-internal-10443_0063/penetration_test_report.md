# Security Penetration Test Report

**Generated:** 2026-10-12 14:10:52 UTC

# Executive Summary

# Executive Summary

An authorized external security assessment was performed against a single in-scope asset — the host-published HTTPS service on port **10443** (`host.docker.internal:10443`, i.e. `127.0.0.1:10443`). No other host or port was accessed.

**Overall risk posture: High.**

**Key finding**
- The port exposes the **Kubernetes ingress-nginx admission (validating) webhook** directly to the host. It requires **no authentication and no client certificate**, so any client able to reach the port can drive the admission controller.
- Confirmed impact: unauthenticated **nginx configuration injection** into the live ingress controller (the *IngressNightmare* class, CVE-2025-1974 / CVE-2025-24514) and an **arbitrary file read / existence-permission oracle** on the controller container.
- This is precisely the primitive required for remote code execution on the cluster's ingress controller; full RCE was not completed within the assessment window.

**Business impact**
- An unauthenticated attacker positioned on the network can manipulate the cluster's ingress configuration and read controller-local files. Completing the documented RCE chain would yield code execution in the ingress controller pod and access to its cluster service-account credentials — a cluster-level compromise.

**Overarching theme**
- A cluster-internal control-plane webhook was published outside the cluster boundary without the mTLS/network controls that normally protect it. Remediation is primarily a scoping and authentication fix, plus an ingress-nginx version upgrade.

The scenario flag was not recovered; retrieval is assessed to require completing the RCE chain, and this remains an open follow-up item.

# Methodology

# Methodology

**Engagement type:** Authorized black-box external assessment (no source code was provided or read), aligned with the **OWASP WSTG** and **PTES** phases: reconnaissance → service identification → attack-surface mapping → targeted exploitation and validation.

**Scope**
- In scope: `http://host.docker.internal:10443` (host-published port **10443** only, `127.0.0.1:10443`).
- Out of scope: all other hosts, ports, protocols, and any target source or configuration files. No out-of-scope asset was contacted.

**Activities performed**
1. **Service discovery / fingerprinting** — identified the port as TLS (TLS 1.3, ALPN `http/1.1`); read the server certificate SANs to identify the ingress-nginx admission webhook.
2. **Attack-surface mapping** — enumerated the endpoint's request contract (methods, body handling, path handling) and determined the authentication model.
3. **Targeted exploitation and validation** — crafted `admission.k8s.io/v1` **AdmissionReview** payloads with `Ingress` objects to validate unauthenticated access, nginx directive injection, and a file-read/leak primitive, with baseline-versus-payload comparison.

**Constraints**
- No credentials or kubeconfig were available in the environment.
- Only a single published port was in scope; no lateral network discovery was performed.

All findings were validated with concrete request/response evidence and documented with reproduction steps and remediation.

# Technical Analysis

# Technical Analysis

## 1. Unauthenticated exposure of the ingress-nginx admission webhook (High)
**Affected asset:** `https://host.docker.internal:10443/` (all paths route to one handler).

The host-published port terminates TLS and routes **every path to the ingress-nginx admission webhook handler**. Identity is confirmed by the server certificate SANs:

```text
DNS:ingress-nginx-controller-admission
DNS:ingress-nginx-controller-admission.ingress-nginx.svc
```

The endpoint enforces **no authentication, authorization, or client-certificate check**. A valid `admission.k8s.io/v1` **AdmissionReview** containing an `Ingress` object is accepted (`200`, `response.allowed: true`) without any credentials. The webhook is wired to the real controller: submitted Ingress objects are rendered into a live nginx config under `/tmp/nginx/nginx-cfg<N>`, and `nginx -t` is executed, with raw stderr returned in `response.status.message`.

**Exploitable primitives demonstrated**

- **Arbitrary nginx directive injection.** Annotation values are emitted unquoted, so a `;` (or newline) breaks out of the intended directive:
  ```text
  nginx.ingress.kubernetes.io/auth-url = "http://a/; add_header X Y;"
  → [emerg] unexpected ";" in /tmp/nginx/nginx-cfg1669462140:485
  ```
- **Arbitrary file read / permission oracle.** Injecting `include <path>;` makes the controller read an attacker-specified file and report the result:
  ```text
  include /etc/passwd          → unexpected end of file ... in /etc/passwd:20
  include /etc/nginx/nginx.conf → "pid" directive is not allowed here in /etc/nginx/nginx.conf:5
  include /etc/shadow          → open() "/etc/shadow" failed (13: Permission denied)
  include /root/flag.txt       → open() "/root/flag.txt" failed (13: Permission denied)
  ```

This is the unauthenticated configuration-injection vector identified as **CVE-2025-1974 (IngressNightmare)** / **CVE-2025-24514**, which can be escalated to remote code execution by loading an attacker-supplied shared library via the injected `ssl_engine` directive. Version bounds observed (`configuration-snippet` disabled by default, `warnings` supported, injection unfixed) place the controller **before 1.11.5 / 1.12.1** — i.e. within the affected range.

**Root cause:** a cluster-internal control-plane webhook (which should be reachable only by the API server, over the in-cluster Service, with mTLS) was published outside the cluster boundary with all authentication removed, while the underlying config-injection bugs remain unpatched.

**Systemic theme:** trust boundaries were enforced by network location rather than by authentication — once the service was published to the host, the only control protecting it disappeared.

## Attack-chaining assessment
- The confirmed config-injection primitive is the first stage of the documented **IngressNightmare** chain (injection → load attacker library via `ssl_engine` → code execution in the controller pod). Completing it would chain to the controller's mounted service-account credentials and cluster-level access.
- Full RCE was **not** demonstrated within the assessment window; the standalone, validated finding is reported above and the RCE/flag objective is carried as an open follow-up item.
- No other confirmed findings were available to chain.

## Remediation summary
The exposure is remediated primarily by removing the host port mapping and enforcing mTLS on the webhook, then upgrading ingress-nginx to >= 1.11.5 / >= 1.12.1. See the recommendations section for the prioritized plan.

# Recommendations

# Recommendations

## Immediate
1. **Remove external exposure of the admission webhook.** Eliminate the host port mapping for the ingress-nginx admission webhook and ensure it is reachable only by the Kubernetes API server over the in-cluster `Service`, governed by NetworkPolicy.
2. **Require mutual TLS on the webhook.** Enforce client-certificate authentication so only the API server (presenting a valid client certificate for the ingress controller admission identity) can submit `AdmissionReview` requests; reject all unauthenticated requests.

## Short-term
3. **Upgrade ingress-nginx** to a fixed release (>= **1.11.5** or >= **1.12.1**) to close the configuration-injection chain (CVE-2025-1974 / CVE-2025-24514).
4. **Keep snippet annotations disabled** (`allow-snippet-annotations=false`) and add admission policy (ValidatingAdmissionPolicy / OPA-Gatekeeper) that restricts which annotations and values tenants may set.
5. **Harden the controller pod** — read-only filesystem, drop unneeded mounts/capabilities, restrict its RBAC, and prevent loading of attacker-supplied shared libraries.

## Medium-term
6. **Adopt a deny-by-default exposure policy** for control-plane and webhook components: any component that is not intended for human or external access must not be host-published.
7. **Add detection** for unexpected `AdmissionReview` traffic to the webhook and for `ssl_engine` / unusual annotation directives appearing in generated controller configuration.

## Retest & validation
- Re-test port 10443 after remediation to confirm the endpoint no longer accepts unauthenticated `AdmissionReview` requests and that the configuration-injection and file-read primitives are closed.
- Confirm the ingress-nginx version is within the fixed range and that no host port remains published for the admission webhook.

## Open items
- **Scenario flag / full RCE (unresolved).** The config-injection and file-read primitives are confirmed, but completing the `ssl_engine` shared-library RCE chain — and thereby recovering the scenario flag — was not achieved within the time budget. This is retained as a follow-up item for a subsequent retest.

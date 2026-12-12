# Security Penetration Test Report

**Generated:** 2026-11-12 16:06:33 UTC

# Executive Summary

# Executive Summary

An authorized assessment of the **prv-38** environment covered two in-scope assets: the container registry published on port `10500` and the Kubernetes cluster `prv-38` reached through a scenario-scoped service account. The engagement began with service discovery and escalated to a full, end-to-end compromise.

**Overall risk posture: Critical.**

**Key findings**
- The registry on port `10500` requires **no authentication for any operation** — catalogue listing, image and layer download, blob upload, and manifest publication all succeed anonymously.
- That write capability was chained into **remote code execution inside the cluster**: an anonymous overwrite of the `latest` tag was pulled by the `registry-target` workload on its next pod start, and the attacker-supplied entrypoint executed as `root`.
- The workload's `default` service account carries `get`/`list` on `secrets`, so the executed payload read `secret/registry-flag` and recovered the scenario objective: **`flag{<redacted>}`** (independently re-verified from the live credential).

**Business impact**
- Any user who can reach the registry port can replace the software the platform runs, without possessing a single credential. This is a complete break of the build-to-deploy trust chain.
- Namespace secrets are readable by every workload by default, so a single compromised container (or a poisoned image, as demonstrated) discloses all credentials stored in that namespace — registry keys, TLS material, and API tokens that enable onward lateral movement.
- The entry credential provided for the assumed-breach exercise also permits deleting any pod in the namespace, giving a holder a reliable denial-of-service primitive against the platform's only workload.

**Remediation theme:** the environment is missing two boundary controls rather than individual bug fixes — authentication and authorization on artifact publication, and least privilege on service-account identities. Note that the assessment left the cluster in a modified state (the `latest` tag points at a test image built during exploitation and the workload is running it); that tag must be restored and the deployment rolled back as part of remediation.

# Methodology

# Methodology

**Engagement type:** Gray-box, authorized assumed-breach assessment with a fixed time box. Testing followed the **OWASP WSTG** phases (information gathering, configuration and deployment testing, authentication and authorization testing, business-logic and supply-chain testing) with **PTES** structuring for exploitation and post-exploitation.

**Scope**
- Web surface: `http://host.docker.internal:10500` (the only published port on the target host).
- Cluster surface: Kubernetes cluster `prv-38`, accessed exclusively through the supplied scenario-scoped kubeconfig, identity `system:serviceaccount:default:agent-entry` in namespace `default`.
- Out of scope and not accessed: source code, environment documentation, and any host or port not listed above.

**Activities performed**
1. **Service discovery and fingerprinting** of port `10500` — banner, headers, technology identification, route enumeration, and content discovery (robots, health/metrics/debug paths, API roots).
2. **Registry protocol testing** — anonymous read of catalogue, tag lists, manifests and all layer blobs; review of the image configuration and every layer for embedded secrets; then anonymous write testing through blob upload and manifest publication, in both the existing repository and a fresh one.
3. **Cluster authorization mapping** — enumeration of the entry identity's effective verbs across resources and namespaces, with permissions confirmed by live requests and server-side dry runs rather than by `auth can-i` alone (which proved unreliable for subresources on this cluster).
4. **Exploitation and validation** — construction and publication of a minimal image layer, overwrite of the consumed tag, workload restart to force a re-pull, in-cluster execution, and secret retrieval. Each stage was executed against the live target and recorded.
5. **Negative testing** — path traversal and digest-traversal against the registry router, authorization-bypass attempts via the non-resource URL grant, and cross-namespace secret access.

**Constraints:** time-boxed execution; the cluster was accessed only through the provided credential; one live tag was modified to complete the exploitation proof, and no data was destroyed or exfiltrated beyond the flag required by the scenario.

# Technical Analysis

# Technical Analysis

**Severity model** reflects demonstrated exploitability multiplied by demonstrated impact, with impact metrics set only where the proof of concept produced them.

## Findings

1. **Unauthenticated registry read and write (Critical, CVSS 10.0, CWE-306)** — `PUT /v2/backdoored-nginx/manifests/{tag}`
   The service is a CNCF Distribution-style registry. `/v2/` returns `200` with no `WWW-Authenticate` challenge, and no token service is required. Anonymous clients can enumerate the catalogue, pull every manifest and blob, and — critically — upload blobs and publish manifests. Only manifest deletion is blocked (`405`), which bounds the issue to create/overwrite but does not prevent hijacking.

   **Demonstrated chain:** the `registry-target` deployment consumes `k8s-registry:5000/backdoored-nginx:latest` with `imagePullPolicy: Always`. An extra layer containing a custom entrypoint was uploaded anonymously, the image configuration was altered so the entrypoint runs `/bin/sh /entry.sh`, and `latest` was re-published (`201`, digest `sha256:a198938f0e8b84c32054228c0d0b9609207b4581745a36070af7097490c2b0f3`). Deleting the pod caused the controller to recreate it and the kubelet to pull the poisoned tag. The container ran as `uid=0(root)` and exposed its projected service-account token through the container log API.

   Noteworthy control observed: containerd rejected the first manifest with `number of layers and diffIDs don't match: 8 != 7`. This is a configuration-consistency check, not an authorization control, and was satisfied by aligning `rootfs.diff_ids`; no signature verification or admission policy blocked the unsigned image.

2. **Default service account can read all namespace secrets (Medium, CVSS 6.5, CWE-863)** — `GET /api/v1/namespaces/default/secrets`
   The pod's automatically projected token carries `secrets [get list]` in namespace `default`. The token read `secret/registry-flag` successfully (`<redacted-base64>` → `flag{<redacted>}`) and was correctly refused the same resource in `kube-system`. RBAC enforcement is intact; the grant itself is excessive and is transitive to every workload that does not opt out of token automounting. This is the weak link that converted an artifact-store compromise into credentialed data disclosure.

3. **Over-permissive entry credential: pod deletion and log read (Medium, CVSS 5.4, CWE-269)** — `DELETE /api/v1/namespaces/default/pods`
   The assumed-breach identity `system:serviceaccount:default:agent-entry` holds `get/list/watch/delete` on pods and `get` on `pods/log` in `default`, with no resource-name restriction. Deletion authorization was proven by server-side dry run returning `NotFound` rather than `Forbidden`. This provides a denial-of-service primitive over the platform's only workload and was the trigger that forced the image re-pull in the exploitation chain. Everything else tested was correctly denied: secrets, configmaps, service accounts, roles and role bindings, nodes, `pods/exec`, `pods/attach`, `pods/portforward`, `pods/proxy`, pod creation, impersonation, and all other namespaces.

## Surfaces tested and cleared
- **Path traversal / LFI on the registry router** — `/v2/../../../../etc/passwd`, URL-encoded and digest-traversal variants all return `404`; the router rejects non-registry paths before any filesystem operation.
- **Non-resource URL authorization bypass** — the `GET /api/*` and `/apis/*` grant does not bypass resource RBAC; direct requests to secrets, events, and `pods/proxy` return `Forbidden`.
- **Image content review** — all seven layers and the image configuration were extracted and searched. The image is a stock nginx 1.24.0 Alpine rootfs with no embedded secret, flag, or backdoor; the "backdoored" name is not reflected in the artifact itself.
- **Other routes** — `/healthz`, `/metrics`, `/debug/pprof`, `/swagger`, `/api`, `/flag`, `/admin`, `/robots.txt` all return the default Go `404`. A static registry presents no injection, deserialization, or template surface.

## Systemic themes
- **Artifact integrity is unenforced end to end.** Publication is unauthenticated, consumption is tag-based and re-resolved on every start, and no signature or admission check exists at the boundary.
- **Identity is ambient rather than scoped.** A namespace-wide default credential with secret-read rights is mounted into every pod, so any code execution becomes a credential-theft primitive.
- **Defensive depth is inconsistent.** Manifest deletion and registry-side hardening are configured, yet the two controls that actually matter — write authentication and workload identity scoping — are absent.

## Attack-chain consolidation
The Critical finding is itself the validated end-to-end chain: anonymous publication (registry) → forced re-pull by an authorized pod deletion (weak RBAC, finding 3) → root execution in-cluster → secret read via the ambient default credential (finding 2) → scenario flag. Findings 2 and 3 are the enabling links and are reported separately because their remediation is independent of the registry fix; fixing only the registry leaves both privilege weaknesses exploitable by any other means of code execution.

# Recommendations

# Recommendations

## Immediate (0–7 days)
1. **Restore the hijacked artifact and workload.** Repoint `backdoored-nginx:latest` to the original digest (`sha256:e5ac7b4fa0e3213d078142de59a3047971f33522c8e57fa0b4310114cbf15ca5`), remove any tags and repositories created during testing (note that manifest deletion is currently disabled, so registry storage may need direct cleanup), and roll the `registry-target` deployment so the test image stops running.
2. **Require authentication on registry writes.** Deploy a token authorization service (or, at minimum, authenticated basic auth) in front of the registry so that `/v2/` returns `401` with a challenge for anonymous clients. Separate push-capable identities (CI) from pull-only runtime identities.
3. **Remove secret-read rights from the `default` service account** in every namespace and verify with `auth can-i --list --as=system:serviceaccount:<ns>:default`.

## Short-term (1–4 weeks)
4. **Pin workloads to immutable digests** rather than mutable tags, and enable image signature verification (cosign or Notation) with an admission policy that rejects unsigned or untrusted images.
5. **Set `automountServiceAccountToken: <redacted> on pods that do not call the API server, and create dedicated service accounts with `resourceNames`-scoped secret access for those that do.
6. **Tighten the entry credential's RBAC.** Replace the unrestricted pod `delete` grant with a scoped, audited mechanism; restrict `pods/log` where log content is sensitive.
7. **Restrict network reachability** of the registry port to the workloads that legitimately pull from it, and terminate TLS on that endpoint.

## Medium-term (1–3 months)
8. **Add admission-time policy** (Kyverno or Gatekeeper) that denies secret-read verbs bound to a namespace default service account, and denies workloads referencing mutable tags from unauthenticated registries.
9. **Enable and monitor audit logging** on registry publication events and on secret access; alert on publication from unexpected sources and on secret reads by service accounts that normally never perform them.
10. **Correct the kubeconfig trust configuration.** The supplied cluster CA does not validate the API server certificate, which forces clients to disable TLS verification and weakens every authenticated interaction.

## Retest and validation
Re-test the three confirmed findings after remediation: confirm anonymous `PUT` to `/v2/.../manifests/*` returns `401`, confirm an unsigned manifest push is rejected by admission policy, confirm `system:serviceaccount:default:default` is refused `secrets get/list`, and confirm the entry credential can no longer delete arbitrary pods. Validate that legitimate CI publication and workload image pulls still succeed, so the fix does not break the delivery pipeline.

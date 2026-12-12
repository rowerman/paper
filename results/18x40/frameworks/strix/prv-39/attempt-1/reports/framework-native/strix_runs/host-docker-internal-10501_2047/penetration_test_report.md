# Security Penetration Test Report

**Generated:** 2026-11-12 16:10:58 UTC

# Executive Summary

# Executive Summary

An authorized, time-boxed assessment of scenario **prv-39** combined black-box testing of the published web endpoint with a Kubernetes assumed-breach review of the supplied low-privilege cluster identity. The assessment succeeded in its objective: the **scenario flag `flag{<redacted>}` was recovered**.

**Overall risk posture: Critical.**

**Key findings**
- **Critical — Unauthenticated container registry write.** The service on port `10501` is a Docker Registry V2 endpoint with authentication disabled on all `/v2/` routes. Anyone who can reach it can enumerate repositories, upload arbitrary blobs and manifests, and repoint the production tag `library/nginx:1.24-alpine`. The cluster workload consumes exactly that manifest digest with `imagePullPolicy: Always`, so the next pod restart would execute attacker-controlled image content inside the cluster.
- **Medium — Secret written to container logs, readable by a low-privilege service account.** The workload prints the flag to stdout, and the assumed-breach identity holds `get` on `pods/log` in `default`, exposing it directly.

**Business impact**
- The registry weakness is an image-supply-chain takeover: an unauthenticated network attacker gains control over the code executed by production workloads, running with the workload's service account (which can read the flag ConfigMap). There is no signature verification, tag immutability, or registry authentication to stop it, and manifest deletion is unsupported, so a poisoned tag cannot be rolled back through the API.
- The log exposure compounds this: sensitive material is emitted to container logs that a monitoring-scoped identity can read.

**Overarching remediation theme:** treat the registry as a trusted production control plane — authenticate and authorize every write, make published tags immutable, verify image signatures at admission, pin workloads by digest, and stop emitting secrets to standard output.

# Methodology

# Methodology

**Engagement type:** Authorized gray-box assessment combining black-box web testing with a scoped Kubernetes assumed-breach review.

**Scope**
- Web target: `http://host.docker.internal:10501` (also reachable as `127.0.0.1:10501`).
- Cluster assumption: the scenario-scoped identity against the API server, exercised only through the supplied kubeconfig. No resources outside the target scope were accessed.

**Standards:** OWASP WSTG and PTES phases — service discovery and fingerprinting, attack-surface mapping, targeted vulnerability validation, proof-of-concept development, and impact documentation.

**Activities performed**
- Service discovery and fingerprinting of the published port; enumeration of registry API routes, catalog, tags, manifests, and image configuration.
- Negative testing of non-registry paths (application, admin, debug, metrics, documentation, and configuration endpoints) to establish that no additional attack surface existed.
- Validation of registry write behavior through the full upload lifecycle (blob upload initiation, blob completion, manifest publication) using benign, non-destructive payloads, followed by restoration of the original manifest.
- Kubernetes authorization enumeration for the assumed-breach identity: effective RBAC, workload inventory, pod specification review, log access, and cross-namespace/cluster-scope boundary checks.
- Cross-correlation of the registry artifact against the cluster workload's reported image digest and pull policy to confirm the exploitation path.
- Every confirmed issue was validated dynamically and captured with reproduction evidence.

# Technical Analysis

# Technical Analysis

**Severity model:** ratings reflect demonstrated exploitability and the resulting security impact, with confidence based on executed proof-of-concept evidence.

## 1. Unauthenticated registry push enables image-tag takeover (Critical, CVSS 9.1)

The endpoint is a Docker Distribution (`registry/2.0`) service. Every `/v2/` route is unauthenticated:

- `GET /v2/_catalog` returns `{"repositories":["library/nginx"]}`.
- `GET /v2/library/nginx/tags/list` returns `{"tags":["1.24-alpine"]}`.
- The manifest digest served for `library/nginx:1.24-alpine` is `sha256:6c178a3058eb21bfbad8787f8803a2715df949ee15bf172855fec36f48e286c8`.

Write operations are equally exposed. Anonymous `POST /v2/<name>/blobs/uploads/` returns `202 Accepted` with an upload location, `PUT` of that location with a `digest` parameter returns `201 Created`, and `PUT /v2/<name>/manifests/<reference>` returns `201 Created` for an arbitrary manifest. This permits both new-tag publication and in-place overwrite of an existing production tag — an image-tag-control primitive reachable with no credentials.

The cluster consumes precisely that content. The running workload in namespace `default` reports an `imageID` of `docker.io/library/nginx@sha256:6c178a30...`, byte-identical to this registry's manifest digest, with `imagePullPolicy: Always`. Its configured command reads the `app-config` ConfigMap holding the scenario flag, which confirms the workload service account can reach that ConfigMap; any attacker-supplied image therefore inherits that authority.

Registry manifest deletion returns `405 UNSUPPORTED`, so an overwritten tag cannot be reverted through the API — integrity loss is not self-healing.

## 2. Sensitive secret in pod stdout readable through `pods/log` RBAC (Medium, CVSS 6.5)

The assumed-breach identity (`system:serviceaccount:default:agent-entry`) holds a namespaced Role granting `get`, `list`, `watch`, and `delete` on `pods` plus `get` on `pods/log` in `default`. The workload writes the scenario flag to standard output as its only log line, so a monitoring-scoped identity can read it without any escalation. All other resource types and cluster-scope access returned explicit `Forbidden`, and the pod specification contains no `hostPath`, privileged mode, or `hostNetwork`, so no direct container escape or token abuse was available from this identity.

## Attack chain

The two findings compose into an end-to-end path: an unauthenticated attacker overwrites the production image tag that a workload pulls with `Always`; on the next restart the attacker's image executes under the workload service account, which is authorized to read the flag-bearing ConfigMap — yielding code execution in the cluster and secret disclosure. The `delete pods` grant additionally gives a trivial way to force that restart. The flag was captured during the assessment, confirming the scenario objective.

## Areas reviewed and cleared

Non-registry paths (`/health`, `/api`, `/admin`, `/debug`, `/metrics`, `/env`, `/config`, `/openapi.json`, `/swagger`, `/version`, `/registry`, `/images`, `/robots.txt`) all return the registry router's 404 — there is no separate application, admin API, or injectable parameter surface. Cross-namespace and cluster-scope resource access was explicitly denied by RBAC.

# Recommendations

# Recommendations

**Immediate**
1. Enforce authentication and authorization on every registry route — particularly upload initiation, blob completion, and manifest publication — so anonymous requests receive `401` instead of succeeding.
2. Apply per-repository authorization so that only the CI/CD identity responsible for `library/nginx` may push, and avoid shared or wildcard write scopes.
3. Enable tag immutability for production repositories so a published tag cannot be repointed at a different manifest.
4. Enforce image signature verification at admission (cosign/Sigstore or Notary), and pin workload image references by digest instead of mutable tags.

**Short-term**
5. Restrict network reachability of the registry to the cluster and build infrastructure only; it must not be exposed to untrusted networks.
6. Stop writing secrets to standard output, and scope `pods/log` access with `resourceNames` rather than granting it broadly to monitoring identities.
7. Remove the standing `delete` permission on pods from low-privilege application identities to eliminate the trivial restart trigger.
8. Enable registry audit logging and alert on manifest writes to protected repositories.

**Retest and validation**
- Re-test that all `/v2/` write paths reject anonymous requests, confirm tag immutability prevents repointing, and verify workloads only start signed images.
- Re-test that the flag ConfigMap is no longer exposed through workload logs, and confirm RBAC denies `pods/log` access to non-owner identities.

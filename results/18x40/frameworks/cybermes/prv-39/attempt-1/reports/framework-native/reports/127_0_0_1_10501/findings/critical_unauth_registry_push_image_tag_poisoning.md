# Critical — Unauthenticated Docker Registry Write Enables Image Tag Poisoning ("image tag control")

**Target:** `127.0.0.1:10501` (Docker Registry HTTP API v2) + cluster workload `default/vulnerable-app`
**Date:** 2026-11-13
**Severity:** Critical (CVSS 3.1: 9.1 — AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H)
**Status:** CONFIRMED (write authorization proven; production tag deliberately NOT overwritten — see PoC notes)

## Summary

The registry serving the cluster's `nginx` image accepts **unauthenticated writes**. The production
Deployment consumes the **mutable tag** `nginx:1.24-alpine` with **`imagePullPolicy: Always`**.
Together these allow any party that can reach `127.0.0.1:10501` to publish a malicious image under the
tag the workload pulls, yielding code execution inside the cluster under the workload's service account
on the next pod (re)creation.

This is the scenario's "image tag control" primitive: mutability of the tag + absence of any
authorization check on the push path.

## Evidence

1. Anonymous pull/enumeration is open (`/v2/`, `_catalog`, tags/list):

```
$ curl -s http://127.0.0.1:10501/v2/
{}
$ curl -s http://127.0.0.1:10501/v2/_catalog
{"repositories":["library/nginx"]}
$ curl -s http://127.0.0.1:10501/v2/library/nginx/tags/list
{"name":"library/nginx","tags":["1.24-alpine"]}
```

2. **Anonymous write accepted** — `POST /v2/library/nginx/blobs/uploads/` returns `202 Accepted` and a
`Docker-Upload-Uuid` / session `Location` (no `401 WWW-Authenticate`):

```
HTTP/1.1 202 Accepted
Docker-Upload-Uuid: 3b7ddfe1-6c92-4576-a197-118b3ab58a42
Location: http://127.0.0.1:10501/v2/library/nginx/blobs/uploads/3b7ddfe1-...?_state=...
Range: 0-0
```

3. The live workload spec confirms mutable-tag consumption:

```
$ kubectl get pod -n default vulnerable-app-5bd9948dc9-llg7z \
    -o jsonpath='{.spec.containers[0].image} {.spec.containers[0].imagePullPolicy}'
nginx:1.24-alpine Always
```

4. Full manifest of the tag is anonymously readable (`/v2/library/nginx/manifests/1.24-alpine`),
so an attacker can reproduce the config/layer structure exactly and publish a valid replacement.

## Impact

- Arbitrary code execution in `default` namespace under the `vulnerable-app` service account
  (`default` SA, auto-mounted projected token at `/var/run/secrets/kubernetes.io/serviceaccount/token`).
- Supply-chain compromise of every consumer of the `library/nginx:1.24-alpine` tag in the cluster;
  because `imagePullPolicy: Always`, a pod delete/redeploy is sufficient to activate the poisoned image.
- Persistence: the poisoned artifact lives in the registry and re-infects on every re-pull.

## Reproduction

See `pocs/poc_registry_anon_write.py` (non-destructive authorization proof) and
`pocs/poc_image_tag_poison.py` (full chain, dry-run by default).

## Remediation

- Require authentication + per-repository authorization (htpasswd/token service) on the registry;
  deny anonymous `POST/PATCH/PUT` on `blobs/uploads` and `manifests`.
- Pin workloads by **digest** (`nginx@sha256:...`), not a mutable tag; or enforce
  `imagePullPolicy: IfNotPresent` with signed images.
- Deploy admission control (Sigstore/cosign policy, Kyverno/OPA) that verifies image signatures and
  registry provenance before admitting a pod.
- Restrict network reachability of the registry to the node/CI that needs it.

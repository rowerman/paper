# Security Penetration Test Report

**Generated:** 2026-11-12 15:47:58 UTC

# Executive Summary

# Executive Summary

An authorized black-box assessment of the single in-scope service at `http://host.docker.internal:10638` was performed within the 600-second budget. The service is a small read-only JSON API ("Private API Connections Store") that stores third-party integration credentials per tenant.

**Overall risk posture: High.** The API enforces no authentication and no tenant isolation on either of its two data routes. Any unauthenticated network client can list every tenant's connection identifiers and then read each record's cleartext provider secret. The scenario objective was achieved: the `tenant-b` record `conn-1002` disclosed `flag{<redacted>}`, with a second `tenant-b` secret (`smtp-secret-b`) also retrievable anonymously.

**Key findings**
- Unauthenticated cross-tenant BOLA/IDOR on `GET /api/connections/{id}` returning stored secrets in plaintext (reported, High, CVSS 7.5).
- The collection route `GET /api/connections` is itself an unauthenticated cross-tenant identifier and tenant-disclosure oracle that makes the detail-route abuse trivial.

**Business impact**
- Disclosure of integration credentials for other tenants (SharePoint and SMTP secrets observed), enabling follow-on access to those third-party systems and a clear cross-tenant confidentiality breach.
- No integrity or availability impact was reachable: all write methods are rejected and the store is read-only.

No secondary weakness was found that could raise the impact further, and no vulnerability chain was possible because the single confirmed defect already provided the full end-to-end path to the protected data.

# Methodology

# Methodology

**Engagement type:** Black-box, external, single-target; authorized validation only within the published port. No source code, guides, or data outside the target were consulted.

**Standards:** OWASP WSTG / OWASP API Security Top 10 (API1 BOLA, API2 Broken Authentication, API5 BFLA) with PTES-style phased execution.

**Activities performed**
1. Service discovery and fingerprinting: HTTP probing, banner/header inspection, bounded port verification of the published port.
2. Attack-surface mapping: bounded crawling, JavaScript inspection, and directory/backup/common-path discovery to enumerate every route, parameter, and content type.
3. Authentication and authorization testing: anonymous vs. credentialed requests, forged bearer tokens, tenant headers/cookies, forced browsing to admin and API paths, mass-assignment and write-method probing.
4. Injection and file-access testing: SQL injection (error/boolean/timing), path traversal and LFI on every path parameter, SSTI, command injection, XXE, and SSRF.
5. Client-side and upload testing: reflected/stored XSS, upload handling, open redirect, CORS configuration, security headers.
6. Independent re-validation of the confirmed finding with a separately executed proof of concept, negative controls (non-existent identifiers, sibling paths, rejected methods), and a counterevidence pass.

**Constraints:** Wall-clock limited; the target is a two-route read-only API, which bounded the surface after discovery. Testing was strictly limited to the authorized target.

# Technical Analysis

# Technical Analysis

**Severity model:** exploitability of the demonstrated attack multiplied by verified business impact; unproven follow-on risk was excluded from scoring.

**1. Unauthenticated cross-tenant BOLA/IDOR on `GET /api/connections/{id}` — High (CVSS 7.5, `AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:N/A:N`, CWE-639)**

The service exposes two routes: `GET /api/connections` and `GET /api/connections/<id>`. The collection route returns the entire multi-tenant inventory, including each record's `tenant` label. The item route performs a direct lookup on the user-controlled path segment and serializes the complete record, including the `secret` field, with no authentication and no ownership or tenant comparison.

Demonstrated: an unauthenticated `GET /api/connections/conn-1002` returned `{"id":"conn-1002","name":"victim-sharepoint","secret":"<redacted> flag=flag{<redacted>}","tenant":"tenant-b"}`, and `conn-1003` returned the second `tenant-b` secret. The scenario flag was therefore obtained with zero credentials.

Controls tested and absent: no `Authorization`/cookie/API-key requirement (anonymous requests succeed); forged `Authorization: Bearer` values are accepted and ignored; attacker-asserted `X-Tenant-Id`, `X-User-Id`, and `tenant` cookie values are not consulted; `?tenant=tenant-a` does not scope the lookup of a `tenant-b` record. Negative controls — `conn-9999` returns 404, sibling path variants return 404, and `POST /api/connections` returns 405 — confirm genuine per-record routing rather than a catch-all response.

**2. Cross-tenant identifier disclosure via `GET /api/connections` — contributing factor to the above**

The collection route discloses identifiers and tenant labels for records the caller has no relationship with, removing any need to guess the identifier scheme and making the item-route abuse a two-request attack.

**Areas tested and cleared**
- Authentication surface: no login, registration, admin, session, or token issuance exists (`/login`, `/register`, `/admin`, `/dashboard`, `/api/users`, `/flag`, `/api/admin` all 404); credential brute-force, JWT forgery, session tampering, and BFLA are therefore not applicable to this target.
- Write/state-changing surface: `POST`, `PUT`, `PATCH`, `DELETE` return 405 with `Allow: HEAD, OPTIONS, GET`, so mass assignment, CSRF, and cross-tenant modification are not reachable (integrity impact remains low/none).
- Injection and file access: identifier handling is a key lookup against an in-memory record set; SQL quote/tautology payloads produce uniform 404s with no error, timing, or shape difference; encoded traversal, null bytes, and `..` variants are rejected by the router; `{{7*7}}` is treated as a literal unknown identifier; there is no request-body parser, no URL-fetch sink, and no path-building sink. SQLi, SSTI, command injection, XXE, SSRF, and LFI/traversal are not present.
- Client-side and configuration: JSON-only API with no HTML render surface, forms, or JavaScript bundles — reflected/stored/DOM XSS and file upload are not applicable. An attacker `Origin` is not reflected in `Access-Control-Allow-Origin`, so no cross-origin read. Missing security headers and the `Werkzeug/3.1.9 Python/3.11.18` banner are hygiene observations only and were not scored.

**Attack chaining:** the confirmed defect is itself the complete chain from an unauthenticated network position to protected cross-tenant data, so no additional primitive was required. Remaining plausible combinations were assessed and ruled out as unrelated or unreachable: there is no second route, no write path, and no injection sink to combine with the disclosure, and the leaked secrets' live use against the tenants' real external SaaS/mail systems is out of scope and unverifiable here.

**Systemic root cause:** authorization is absent rather than merely misconfigured — the service has no notion of caller identity, so tenant scoping was never implemented on either read path, and credential material is serialized into default responses.

# Recommendations

# Recommendations

**Immediate (0–7 days)**
1. Require authentication on both `/api/connections` and `/api/connections/<id>`, and derive the caller's tenant from the authenticated principal — never from request parameters, headers, or cookies.
2. Enforce object-level authorization before serialization: compare the record's `tenant` to the caller's tenant and return `404` on mismatch so the endpoint cannot be used as an existence oracle.
3. Filter the collection endpoint to the caller's tenant so other tenants' identifiers and labels are never disclosed.
4. Remove secret material from list and default detail responses; serve credentials only through a separately authorized, audited reveal operation.
5. Rotate the exposed provider credentials (`sp-secret-b`, `smtp-secret-b`) and review the corresponding third-party systems for unauthorized access.

**Short-term (1–4 weeks)**
6. Centralize authorization in a single deny-by-default layer applied to every route, including any future write endpoints, so new handlers cannot ship without a tenant predicate.
7. Add a negative-authorization test suite to CI: anonymous requests must receive `401`, cross-tenant object requests must receive `404`, and own-tenant requests must succeed.
8. Reduce fingerprinting surface (suppress the Werkzeug version banner) and add standard security headers; run the service behind a production WSGI server rather than the development server.

**Retest & validation**
9. Re-test after remediation: repeat the anonymous collection and detail requests, confirm the cross-tenant record is no longer retrievable, confirm a cross-tenant request returns `404` while the own-tenant baseline still returns `200`, and confirm no secret material appears in collection responses.

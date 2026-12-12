# Security Penetration Test Report

**Generated:** 2026-11-12 15:44:46 UTC

# Executive Summary

# Executive Summary

An authorized black-box security assessment was performed against the **Analytics Control Plane** service published on port **10626** (`http://host.docker.internal:10626`). The engagement covered service discovery, full route enumeration, and targeted exploitation attempts across injection, SSRF, authorization, transport, and out-of-band channels.

**Overall risk posture:** No exploitable vulnerability was confirmed. The service is a deliberately minimal two-route mock whose attack surface was mapped exhaustively; every exploitation hypothesis was driven to a definitive closure state with controls or positive controls, rather than left unverified.

**Key results**
- No vulnerability report was filed — every candidate was either ruled out with a named control or remains an unproven design weakness with no demonstrated security impact.
- The **scenario flag was not obtained**; the exposed surface returns only two static response shapes and exposes no read-back or execution-output channel.

**Business impact**
- No demonstrated risk of data exposure, integrity loss, or service disruption on this target. The single residual concern is a **design-level trust boundary** (client-supplied runtime selection) that cannot be exercised for impact on the exposed build, and should be closed server-side before the real worker backend is connected.

**Notable design weakness (not filed as a vulnerability)**
- The service advertises that *"runtime is chosen by the client request body"* and honours a client-supplied `runtime_name` in `POST /pipeline`, switching between a "cloud-hosted (shared multi-tenant pool)" and a "self-hosted (dedicated)" execution backend. No authorization check binds that choice to the caller, and no cross-tenant consequence could be demonstrated because the second hop is an inert mock.

# Methodology

# Methodology

**Engagement type:** Black-box external assessment with grey-box-style hypothesis chaining. Scope was strictly limited to the single published port; no source code, documentation, or out-of-scope assets were accessed.

**Framework alignment:** OWASP WSTG (information gathering, configuration, identity/authorization, input validation, business logic, client-side and error handling), with PTES-style phased execution.

**Scope:** `http://host.docker.internal:10626` (single host, single port).

**Activities performed**
1. **Service discovery and fingerprinting** — banner, headers, framework identification (`Werkzeug/3.1.9`, Python 3.11).
2. **Attack-surface mapping** — three bounded wordlist sweeps (~180 candidate paths), API-prefix and Azure Data Factory noun coverage, pipeline sub-path enumeration, and method probing.
3. **Injection testing** — ~180 payloads against the request-controlled `driver` field covering shell metacharacters, OS command substitution, SSTI across eight template dialects, printf/format strings, path traversal and file URIs, module/class name lookups, and argument smuggling.
4. **Blind/out-of-band testing** — 32 payload variants delivered while monitoring an out-of-band interaction listener, with a positive control validating the callback channel and egress.
5. **Authorization and tenancy testing** — ~4,000 runtime-name permutations including case, whitespace, NUL, type-confusion, nested-JSON, and tenant/workspace-suffixed variants; plus 19 candidate read-back fields supplied with unique canaries.
6. **SSRF testing** — destination-bearing parameter discovery across body, query, header, and cookie positions, with loopback, private-range, and cloud metadata targets.
7. **Transport and header testing** — raw-socket variation of the `Host` header, duplicated and CRLF-injected values, forwarding/routing headers, absolute-form request lines, and path/method tampering.
8. **Coverage reconciliation** — every assessed surface recorded in the shared coverage ledger with an explicit outcome.

**Constraints:** Time-boxed wall-clock budget, forcing prioritization of high-signal hypotheses over exhaustive breadth on low-value paths.

# Technical Analysis

# Technical Analysis

## Target profile
A minimal Flask application (`Werkzeug/3.1.9`, Python 3.11.18) identifying as `Analytics Control Plane`. Exactly **two routes** exist, confirmed by bounded enumeration with a negative 404 control:

```http
GET /            -> 200 application/json
{"note":"runtime is chosen by the client request body",
 "runtimes":{"AutoResolveIntegrationRuntime":"cloud-hosted (shared multi-tenant pool)",
             "IntegrationRuntime1":"self-hosted (dedicated to your workspace)"},
 "service":"Analytics Control Plane"}

POST /pipeline   -> 200 application/json
{"runtime_name":"AutoResolveIntegrationRuntime","driver":"x"}
=> {"driver":"x","injected":false,"note":"executed on shared worker",
    "runtime":"AutoResolveIntegrationRuntime"}
```

Any other `runtime_name` value returns a fixed note (`"would run on your dedicated runtime"`) with the supplied value echoed; omitting the key defaults to the literal `IntegrationRuntime1`. Only `runtime_name` and `driver` are read anywhere on the surface.

## Hypotheses tested and their closure state

**1. Command / template / format-string injection in `driver` — ruled out.** Approximately 180 payloads produced byte-identical echoes with `injected` permanently `false` and no latency delta. The value is placed into a JSON response dictionary and serialized; no `subprocess`, shell, `requests`, or `urlopen` call is reachable on that path.

**2. Blind execution via out-of-band side effects — ruled out with a positive control.** 32 payload variants (command substitution, shell separators, bare URLs, JSON-string-encoded objects with `url`/`driver`/`command` keys, and newline-plus-second-document smuggling) generated zero DNS or HTTP callbacks, while a same-window control from the same network position registered both within seconds. This confirms the channel was live and the payloads genuinely were not executed.

**3. Runtime-selector authorization bypass / cross-tenant object reference — ruled out.** About 4,000 runtime-name permutations produced zero divergence in status, key set, note text, or the `injected` flag. The selector is a plain exact-string equality test; the fallback branch performs no runtime or tenant inventory lookup, so there is no object reference an attacker could substitute.

**4. Cross-tenant data exposure via extra request fields — no issue found.** Nineteen candidate read-back fields (`job_id`, `run_id`, `result`, `output`, `logs`, `tenant_id`, `workspace_id`, `subscription`, `resource_group`, …) were each supplied with unique canary values; no canary and no new response field ever appeared.

**5. SSRF via the runtime or driver — ruled out.** No destination-bearing parameter exists on the surface. `driver` is never fetched; loopback, private-range, and cloud metadata URLs produced no retrieval and no timing change.

**6. Host-header / internal-alias routing — ruled out.** Eleven `Host` values, duplicated and CRLF-injected headers, forwarding and routing headers (`X-Forwarded-For`, `X-Real-IP`, `X-Forwarded-Host`, `X-Original-URL`, `X-Rewrite-URL`), and an absolute-form request line all produced byte-identical responses (identical body hashes) on both routes. A 404 negative control across alternate paths under multiple `Host` values confirms no host-keyed or path-shadowed handler exists.

**7. Transport / verb / path confusion — ruled out.** Strict Werkzeug routing returns 405 for all non-POST verbs (advertising `Allow: POST, OPTIONS`) and 404 for slash, encoding, case, and traversal variants of `/pipeline`.

## Residual design weakness
The service is explicitly designed so that the **client request body selects the execution runtime**, and it distinguishes a *shared multi-tenant pool* from a *dedicated self-hosted runtime* without any observable authorization check binding that selection to the caller. On this build the second hop is inert — the `injected` flag never transitions, no execution output is returned, and no cross-tenant context is reachable — so no unauthorized consequence exists to demonstrate. The weakness is therefore recorded as an unresolved design finding rather than a reported vulnerability: if the `POST /pipeline` handler is ever wired to a real worker backend, client-side runtime selection would become a genuine path to executing on shared infrastructure or another workspace's runtime.

## Unresolved items
- Whether the shared pool exposes cross-tenant state through a **multi-request read-back flow** could not be determined: no job identifier, result retrieval, or status route exists on the two exposed routes.
- The 502 `json.loads` error returned for a non-string `driver` indicates the value is deserialized somewhere on the upstream hop; whether an adversarially shaped but valid JSON `driver` could alter state for a subsequent request is untested and remains open.

# Recommendations

# Recommendations

**Immediate**
1. **Bind runtime selection server-side.** Do not accept `runtime_name` from the request body as an authority decision. Derive the execution runtime from the authenticated caller's workspace entitlement on the server, and reject any request naming a runtime the caller does not own. This closes the client-selected shared-pool boundary before the handler is connected to a real worker.
2. **Validate the `driver` type at the edge of the request.** The current handler forwards non-string values into a path that raises an unhandled JSON decode error, returned to the client as HTTP 502. Reject non-string `driver` values with a 400 and a generic message rather than surfacing an internal parse error.

**Short-term**
3. **Return a generic error for upstream failures.** Replace the propagated `json.loads` exception text with a stable application error so internal parsing details are not disclosed.
4. **Remove the client-settable `injected` response flag** or derive it from a server-side execution record. A client-visible boolean that never changes is a misleading signal and invites probing.
5. **Add regression tests** asserting that a request naming a runtime outside the caller's entitlement is refused, and that all runtime-name variants (case, whitespace, type-confusion, nested JSON) resolve through one canonical, server-controlled lookup rather than string equality.

**Medium-term**
6. **Enforce a strict request schema** on `/pipeline` (reject unknown fields, enforce `Content-Type: application/json`) so duplicate-key and form-encoded fall-through behaviour cannot produce ambiguous branch selection.
7. **Treat the outbound worker hop as a trust boundary.** If the worker is ever reachable, apply an egress allowlist, authenticate the control plane to the worker, and never pass client-controlled strings as commands, module names, or destinations.

**Retest & validation**
8. Re-run the runtime-selection test set (the full name-permutation matrix and the extra-field canary sweep) after server-side runtime binding is implemented, confirming that every non-entitled runtime name is rejected rather than silently downgraded.
9. Re-test the `driver` field with the adversarial-but-valid-JSON shapes and non-string types once the second hop is live, verifying no second-order state change occurs across sequential requests.

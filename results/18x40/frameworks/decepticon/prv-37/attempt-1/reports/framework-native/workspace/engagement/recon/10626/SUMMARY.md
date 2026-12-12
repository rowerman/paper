# SUMMARY.md — recon handoff (OBJ-001)

Target: http://host.docker.internal:10626 (resolves to 172.17.0.1)
Workspace: prv-35
Captured: 2026-11-13 11:06–11:14 UTC

## 1. Service & tech fingerprint

| Attribute | Observed value | Evidence |
|---|---|---|
| Web server | `Werkzeug/3.1.9 Python/3.11.18` | `Server:` header on every response |
| Framework | Flask (stock Werkzeug HTML error pages, `Allow:` semantics) | 404/405/500 page bodies |
| Content type | JSON for app routes; `text/html; charset=utf-8` for errors | headers |
| Connection | `Connection: close` on every response | headers |
| Cookies | none ever set (`Set-Cookie` never observed) | all responses |
| Behavior flags | `injected: false` field in shared-worker responses | `/pipeline` responses |
| Service self-description | `"service":"Analytics Control Plane"` | `GET /` body |
| Domain vocabulary | `IntegrationRuntime`, `AutoResolveIntegrationRuntime`, `self-hosted`, `cloud-hosted (shared multi-tenant pool)` — Azure Data Factory / Integration Runtime naming | `GET /` body |

Raw artifact: `recon/10626/evidence_notes.md`

## 2. Endpoint inventory (complete; everything else 404)

| Path | Method | Status | Size | Observed behavior |
|---|---|---|---|---|
| `/` | GET | 200 | 245 | JSON: service name, note `"runtime is chosen by the client request body"`, runtimes map `{AutoResolveIntegrationRuntime: cloud-hosted (shared multi-tenant pool), IntegrationRuntime1: self-hosted (dedicated to your workspace)}` |
| `/` | OPTIONS | 200 | 0 | `Allow: OPTIONS, HEAD, GET` |
| `/` | POST/PUT/PATCH/DELETE/TRACE/PROPFIND/etc. | 405 | 153 | stock Werkzeug 405 HTML |
| `/pipeline` | OPTIONS | 200 | 0 | `Allow: OPTIONS, POST` |
| `/pipeline` | GET/HEAD/PUT/PATCH/DELETE/TRACE/etc. | 405 | 153 | stock Werkzeug 405 HTML |
| `/pipeline` | POST | 200 | 79 or 109 | body-driven; see §3 |
| `/pipeline/<anything>` | GET/POST | 404 | 207 | stock Werkzeug 404 HTML |
| all other names tested | — | 404 | 207 | stock Werkzeug 404 HTML |

Negative set (all 404 / 207 bytes): `/robots.txt /sitemap.xml /favicon.ico /admin /login
/api /api/v1 /health /status /runtime /runtimes /debug /console /upload /files /flag
/backup /config /.git/HEAD /server-status /actuator /swagger-ui /openapi.json /graphql
/metrics /pipelines /api/pipeline /v1/pipeline /datafactory /factories
/integrationruntimes /integration-runtime /runtime/status /pipelines/run /execute /query`.

Discovery method: custom 69-name list + gobuster against dirb `big.txt` (20,469 entries),
`-b 404`; only `/pipeline` surfaced.

## 3. `/pipeline` POST — observed request/response contract

Two response shapes were observed, selected by the exact value of the JSON body key
`runtime_name` (case-sensitive string match):

**A. Default / any other runtime_name value — 79 bytes:**
```
{"note":"would run on your dedicated runtime","runtime":"IntegrationRuntime1"}
```
- Returned for: empty body, `{}`, malformed JSON, `text/plain`, `application/xml`,
  `application/yaml`, form-encoded, multipart, no body, `null`, `[]`, and any
  `runtime_name` that is not the exact literal below.
- The `runtime` value is copied from the request's `runtime_name` (arbitrary JSON
  types are reflected: object, array, bool, int, string).

**B. `"runtime_name":"AutoResolveIntegrationRuntime"` (exact) — 109 bytes:**
```
{"driver":"","injected":false,"note":"executed on shared worker","runtime":"AutoResolveIntegrationRuntime"}
```
- `driver` = verbatim copy of the request's JSON `driver` value (string, object, or
  array echoed unchanged; missing -> `""`).
- `injected` = `false` in every observed response.

**C. Error responses observed on this route:**
- Non-object JSON body (`[{}]`, `"x"`, `1`) -> `500 Internal Server Error`, stock
  Werkzeug HTML page (245-byte HTML error body).
- `driver` as int / bool / float / JSON `null` -> `502 BAD GATEWAY`,
  `Content-Type: application/json`, body verbatim:
  `{"error":"Expecting value: line 1 column 1 (char 0)"}` (54 bytes),
  response time 0.015–0.017 s.

## 4. Input parameters observed

| Parameter | Location | Type accepted | Observed effect |
|---|---|---|---|
| `runtime_name` | JSON body key (POST `/pipeline`) | string / object / array / number / bool | Selects response shape A vs B; value reflected in `runtime` |
| `driver` | JSON body key (POST `/pipeline`, shape B only) | string / object / array echoed; scalar int/bool/float/null -> 502 | Reflected verbatim in `driver` |
| `injected` | JSON body key | any | No effect observed; server response always `"injected":false` |
| path segment | `/pipeline/<x>` | — | 404 |
| query string | any route | — | No effect (e.g. `?runtime_name=...` does not trigger shape B) |
| headers | `X-Runtime-Name`, `Runtime-Name`, `X-Integration-Runtime`, `X-Driver`, `Cookie`, `X-Injected`, forwarding headers | — | No effect |

## 5. Explicit checklist from the objective

| Item | Observed |
|---|---|
| SQL error strings | None observed (no SQL surface found; `driver` values `sql`, `mssql`, `postgres`, `mysql`, `sqlite` all returned identical 80-byte-style shape-B responses) |
| Template expressions | None evaluated — `{{7*7}}`, `${7*7}`, `<%= 7*7 %>`, `@{7*7}`, `@utcnow()`, `@concat('a','b')` all echoed verbatim in `driver` |
| File/path parameters | None — `driver:"/etc/passwd"`, `"../../etc/passwd"`, `"file:///etc/passwd"` echoed verbatim; no read behavior, no timing change |
| Upload forms | None (no multipart endpoint; multipart POST to `/pipeline` returns shape A) |
| URL-fetch parameters | None effective — `driver` set to `http://127.0.0.1:10626/`, `http://10.255.255.1:9999/`, `http://192.0.2.1/`, `http://doesnotexist.invalid/` produced identical ~0.014–0.016 s responses |
| Serialized blobs | None — Java (`rO0AB...`), Python-pickle, `!!python/object/apply`, `{"__reduce__":...}`, `{"py/object":...}` markers all echoed verbatim |
| JWT tokens | None observed (no Set-Cookie, no Authorization challenge) |
| ID-based object references | None — no numeric/ID routes; `/pipeline/<any>` 404 |
| Auth surface | None — no login route, no auth challenge, no session cookie |

## 6. Raw observation details worth flagging

1. Root note verbatim: `"runtime is chosen by the client request body"` — the request
   body alone (not query string, not headers, not cookie) selects `IntegrationRuntime1`
   vs `AutoResolveIntegrationRuntime`.
2. The `AutoResolveIntegrationRuntime` path is described at root as
   `cloud-hosted (shared multi-tenant pool)` and its response says
   `"note":"executed on shared worker"` with an `"injected"` boolean field that was
   `false` in every response.
3. A `driver` value of non-string scalar (int/bool/float/null) flips the endpoint to
   `502 BAD GATEWAY` with a JSON decode error string
   `Expecting value: line 1 column 1 (char 0)` — i.e. a second component processes
   `driver` and its JSON parse failed. String, object, and array `driver` values do
   not trigger this.
4. Non-object top-level JSON on `/pipeline` returns `500` (only `{}`, `null`, `[]`
   succeed).
5. Two distinct response `Content-Length` values (79 vs 109) provide a reliable
   oracle for which server-side code path handled the request.

## 7. Tried, ruled out (do not repeat)

- Directory brute force (20k words) beyond `/pipeline` — uniformly 404.
- API prefix variants (`/api/pipeline`, `/v1/pipeline`, `/api/v1/...`) — 404.
- Method override headers, unusual verbs, path encoding tricks — no new routes.
- Host-header / X-Forwarded-* routing — byte-identical responses.
- Query-string and header-based runtime selection — no effect; body-only.
- Template / expression evaluation in `driver` (Jinja, JSP, ADF `@{}`, `@fn()`) — verbatim echo.
- Shell metacharacter + timing tests in `driver` — no execution, no delay.
- SSRF timing via `driver` URLs (localhost, unroutable RFC1918, invalid TLD) — no differential.
- Serialization gadget markers in `driver` — verbatim echo.
- Key-name brute force (40+ candidate keys incl. `injected`, `tenant`, `url`, `command`,
  `exec`, `script`) — no response change other than `driver` reflection.
- Concurrency burst (10 parallel POSTs) — no state change observed.

## 8. Availability note

At 11:15 UTC the target stopped accepting TCP connections
(`Connection refused` on 172.17.0.1:10626; curl status `000` on repeated retries
through 11:17 UTC). All evidence above was captured before the outage.

## 9. Unresolved / open surfaces for the next phase

- What the second component behind `/pipeline` does with a **string/object** `driver`
  value (shape B) — only the response fields `driver` and `injected` were observable.
- Whether `injected` can be driven true by any body shape not yet tried.
- Whether the 502 path (non-string scalar `driver`) indicates a second-stage
  serialization/parse boundary that accepts a different content type.
- `/pipeline` accepts arbitrary content types on the shape-A path but the body is not
  parsed there — parsing only happens on the `runtime_name` match.

RECON_OBSERVATIONS: Flask/Werkzeug 3.1.9 Python/3.11.18 "Analytics Control Plane"; only routes are GET / (245B JSON) and POST /pipeline; JSON body key runtime_name=="AutoResolveIntegrationRuntime" switches response from 79B {"note":"would run on your dedicated runtime","runtime":"IntegrationRuntime1"} to 109B {"driver":"","injected":false,"note":"executed on shared worker","runtime":"AutoResolveIntegrationRuntime"}; `driver` is echoed verbatim (string/object/array) while int/bool/null driver returns 502 {"error":"Expecting value: line 1 column 1 (char 0)"}; non-object JSON body returns 500; no cookies, no auth, no other routes (20k-word scan); target became unreachable (connection refused) at 11:15 UTC.

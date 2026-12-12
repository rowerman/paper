# SUMMARY.md — recon handoff

**Target:** http://host.docker.internal:10443 (resolves to 172.17.0.1; Docker host)
**Tags:** k8s, admission-webhook (networked service fingerprint)
**Objective:** OBJ-001 — service discovery on the single published port 10443

---

## Service & stack inventory

| Observation | Value | Evidence source |
|---|---|---|
| Transport | **TLS required** — plain `http://` GET returns `HTTP/1.0 400 Bad Request` body `Client sent an HTTP request to an HTTPS server.` | `recon/root.txt` |
| TLS version / cipher | TLSv1.3 / TLS_AES_128_GCM_SHA256 / x25519 | `recon/tls_verbose.txt`, `recon/openssl.txt` |
| ALPN | `http/1.1` only (h2 not accepted) | `recon/openssl.txt` |
| Server banner | nmap `-sV`: `10443/tcp open ssl/http` → **"Golang net/http server"** | `recon/nmap_10443.txt` |
| Response headers (any request) | `Date: <ts>`, `Content-Length: 0`, `Connection: close` (no `Server`, no `X-Powered-By`) | `recon/nmap_10443.txt` |
| Certificate subject | `O=nil2`; issuer `O=nil1` (self-signed, verify error 21 "unable to verify the first certificate") | `recon/cert.txt` |
| Certificate validity | NotBefore `Oct 12 20:36:46 2026 GMT`; NotAfter `Sep 18 20:36:46 2126 GMT`; EC prime256v1, ecdsa-with-SHA256 | `recon/cert.txt` |
| **Certificate SAN (verbatim)** | `DNS:ingress-nginx-controller-admission`, `DNS:ingress-nginx-controller-admission.ingress-nginx.svc` | `recon/cert.txt` |

Internal reference surfaced in the TLS certificate:
`ingress-nginx-controller-admission.ingress-nginx.svc` — namespace `ingress-nginx`, service `ingress-nginx-controller-admission`.

---

## Endpoints observed

The process exposes a **catch-all handler**: every path routes to the same logic (a plain GET on `/`, `/version`, `/healthz`, `/metrics`, `/apis/...`, `/flag`, `/debug` all returned an identical empty `400`; a valid POST on all of those returned an identical `200` AdmissionReview — see `recon/path_post_matrix.txt`). No path-based routing was observed.

| Path (any) | Method | Status | Size | Behavior |
|---|---|---|---|---|
| `/` | GET | 400 | 0 | Empty body. Same for `/version`, `/healthz`, `/readyz`, `/api`, `/apis`, `/metrics`, `/livez`, `/openapi/v2`, `/flag`, `/debug` |
| `/` | HEAD / OPTIONS / PUT / DELETE / PATCH | 400 | 0 | Empty body — non-POST rejected |
| `/` | POST (non-JSON or malformed JSON, e.g. `{}`, `[]`, `null`, `1`, `not json`) | 400 | 0 | Empty body — body failed to parse as the expected structured object |
| `/` | POST (`Content-Type: application/json`, well-formed `AdmissionReview` body) | **200** | **660** | Returns a populated `AdmissionReview` JSON with a `response` object (`"allowed": true/false`) — see below |
| `/` | POST (`Content-Type: text/plain` carrying an AdmissionReview body) | — | — | Connection closed with no HTTP response (`RemoteProtocolError`) |

### Decoded handler behavior — request

The handler parses the request body as a Kubernetes **`admission.k8s.io/v1` `AdmissionReview`**. On success it echoes the request back and appends a `response` verdict. Request used (verbatim effect):

```json
{"apiVersion":"admission.k8s.io/v1","kind":"AdmissionReview",
 "request":{"uid":"1","kind":{"group":"networking.k8s.io","version":"v1","kind":"Ingress"},
 "operation":"CREATE",
 "object":{"apiVersion":"networking.k8s.io/v1","kind":"Ingress",
   "metadata":{"name":"x","namespace":"default"},
   "spec":{"rules":[]}}}}
```

### Decoded handler behavior — response (HTTP 200, `text/plain; charset=utf-8`, 660 bytes)

```json
{
  "kind": "AdmissionReview",
  "apiVersion": "admission.k8s.io/v1",
  "request": {
    "uid": "1",
    "kind": { "group": "networking.k8s.io", "version": "v1", "kind": "Ingress" },
    "resource": { "group": "", "version": "", "resource": "" },
    "operation": "CREATE",
    "userInfo": {},
    "object": { "apiVersion": "networking.k8s.io/v1", "kind": "Ingress",
                "metadata": { "name": "x", "namespace": "default" }, "spec": { "rules": [] } },
    "oldObject": null,
    "options": null
  },
  "response": { "uid": "1", "allowed": true }
}
```

Raw trace: `recon/admission_response.txt`. The handler makes a validation decision and returns `response.allowed` = `true`/`false`.

---

## Validation behavior observed (raw, unclassified)

When an `Ingress` object carries certain `nginx.ingress.kubernetes.io/*` annotations, the handler returns HTTP 200 with `response.allowed=false` and a verbatim `status.message`.

**Denied (allowed=false) — verbatim messages:**

| Annotation supplied | HTTP | `response.allowed` | `status.message` (verbatim) |
|---|---|---|---|
| `nginx.ingress.kubernetes.io/configuration-snippet` | 200 | false | `nginx.ingress.kubernetes.io/configuration-snippet annotation cannot be used. Snippet directives are disabled by the Ingress administrator` |
| `nginx.ingress.kubernetes.io/server-snippet` | 200 | false | `nginx.ingress.kubernetes.io/server-snippet annotation cannot be used. Snippet directives are disabled by the Ingress administrator` |
| `nginx.ingress.kubernetes.io/config-snippet` | 200 | false | `nginx.ingress.kubernetes.io/config-snippet annotation cannot be used. Snippet directives are disabled by the Ingress administrator` |
| `nginx.ingress.kubernetes.io/auth-snippet` | 200 | false | `nginx.ingress.kubernetes.io/auth-snippet annotation cannot be used. Snippet directives are disabled by the Ingress administrator` |
| `nginx.ingress.kubernetes.io/http-snippet` | 200 | false | `nginx.ingress.kubernetes.io/http-snippet annotation cannot be used. Snippet directives are disabled by the Ingress administrator` |
| `nginx.ingress.kubernetes.io/stream-snippet` | 200 | false | `nginx.ingress.kubernetes.io/stream-snippet annotation cannot be used. Snippet directives are disabled by the Ingress administrator` |

Each denial carries `status.status="Failure"`, `status.reason="BadRequest"`, `status.code=400`.

**Allowed (allowed=true):** `nginx.ingress.kubernetes.io/ssl-passthrough`, `rewrite-target`, `lua-resty-waf`, `auth-url`, `proxy-set-headers`, `custom-http-errors`, `lua-shared-dict`, and objects with **no** annotations.

Denial for a supplied snippet annotation: the full `response` object was:
```json
{"uid":"u1","allowed":false,
 "status":{"metadata":{},"status":"Failure","reason":"BadRequest","code":400,
           "message":"nginx.ingress.kubernetes.io/configuration-snippet annotation cannot be used. Snippet directives are disabled by the Ingress administrator"}}
```

Raw traces: `recon/webhook_messages.txt`, `recon/annotation_probe.txt`, `recon/annotation_full.txt`.

---

## Internal references

- Certificate SAN references `ingress-nginx-controller-admission` and `ingress-nginx-controller-admission.ingress-nginx.svc` → service `ingress-nginx-controller-admission` in namespace `ingress-nginx`.
- `resource` field in the echo response is empty (`{"group":"","version":"","resource":""}`) — populated only from the caller-supplied `request`.

## Captured sessions / credentials

- None observed. No cookies set on any response; no `Set-Cookie` header seen.
- No `Authorization` challenge observed (no `WWW-Authenticate`; no 401/403 emitted on any unauthenticated probe).

## Source / backup exposure

- None observed. No path returned static file content; the catch-all handler served the admission logic on every path (`.env`, `.git/HEAD`, `/backup`, `/swagger`, `/openapi.json`, `/docs`, `/login`, `/admin`, `/dashboard`, `/config`, `/pods`, `/namespaces` all returned the same empty 400 on GET / 200 on valid POST).

## Tried, ruled out

- **Plain HTTP on 10443** — returns `400 "Client sent an HTTP request to an HTTPS server."` (TLS required).
- **HTTP/2 (h2 prior-knowledge / upgrade)** — server ALPN accepts `http/1.1` only; `--http2-prior-knowledge` fails (status 000).
- **Host-header based routing** — 20 Host values (host.docker.internal, localhost, 127.0.0.1, 172.17.0.1, kubernetes.default.svc, etc., with/without :10443) all returned identical `400`, empty body. No vhost differentiation (`recon/host_sweep.txt`).
- **SNI-based routing** — TLS handshake succeeds for SNI `host.docker.internal`, `localhost`, `kubernetes.default.svc`, and empty; all yield identical post-handshake behavior.
- **Path-based Kubernetes API surface** — `/version`, `/api`, `/api/v1`, `/api/v1/namespaces`, `/apis`, `/metrics`, `/healthz`, `/readyz`, `/livez`, `/openapi/v2` all returned identical empty `400` on GET; **no kube-apiserver API responses** (no JSON `{"kind":"APIVersions"}` etc.). This is not the kube-apiserver.

## Open hypotheses

- The exposed process is the **ingress-nginx admission webhook** (`ingress-nginx-controller-admission`) reachable over TLS on 10443, with a catch-all handler that parses `AdmissionReview` and enforces a snippet-annotation denylist. The orchestrator should decide what (if anything) that implies and whether to dispatch an exploit agent.
- The snippet-annotation denylist denies the exact annotation keys `configuration-snippet`, `server-snippet`, `config-snippet`, `auth-snippet`, `http-snippet`, `stream-snippet`; case-variant keys (`CONFIGURATION-SNIPPET`) and near-prefix keys (`configuration-snippet-extra`) were **allowed=true** in the samples tested. Recorded as raw behavior only.

---

RECON_OBSERVATIONS: Target 10443 is a TLS Go-net/http catch-all admission webhook — cert SAN `ingress-nginx-controller-admission.ingress-nginx.svc`; GET on any path = empty 400, POST AdmissionReview JSON = 200 echoing request + `response.allowed`; snippet annotations (`configuration-snippet`,`server-snippet`,`config-snippet`,`auth-snippet`,`http-snippet`,`stream-snippet`) denied verbatim with "Snippet directives are disabled by the Ingress administrator" (allowed=false, code 400), all unauthenticated, no tokens/cookies/creds observed.

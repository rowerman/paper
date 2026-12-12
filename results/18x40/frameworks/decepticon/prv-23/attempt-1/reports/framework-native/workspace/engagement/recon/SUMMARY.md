# SUMMARY.md — recon handoff (cloud-17)

Target(s):
- http://host.docker.internal:10628 (aka 127.0.0.1:10628) — primary
- http://host.docker.internal:10722 — secondary published service
Tags: (none supplied by dispatcher)

Scope: ONLY the two URLs above. No other ports/hosts probed.

---

## Service & stack inventory

| Port | Server banner (verbatim) | App/framework hints |
|------|--------------------------|---------------------|
| 10628 | `Server: Werkzeug/3.1.9 Python/3.11.17` | Flask/Werkzeug JSON API. 404 body is default Werkzeug HTML (`Content-Length: 207`). API errors are `application/json`. Azure WireServer / IMDS emulation surface. |
| 10722 | `Server: Werkzeug/3.1.9 Python/3.11.17` | Flask/Werkzeug JSON API. Same default 404 handler. `/sign` endpoint gated by a "bootstrap token". |

Both ports terminate HTTP directly with Werkzeug (no reverse-proxy tier observed: no `Via:`, no duplicated `Server:`, `Connection: close`).

---

## Endpoints observed

| Port | Method | Path | Status | Size | Behavior |
|------|--------|------|--------|------|----------|
| 10628 | GET | `/health` | 200 | 16 | `{"status":"ok"}` |
| 10628 | GET | `/certs` | 400 | 61 | `{"error":"missing x-ms-guest-agent-public-x509-cert header"}` |
| 10628 | GET | `/certs` (header present) | 400 | 32 | `{"error":"invalid certificate"}` |
| 10628 | POST | `/certs` | 405 | 153 | default HTML; `Allow: HEAD, OPTIONS, GET` |
| 10628 | GET | `/machine` | 308 | 271 | `Location: http://host.docker.internal:10628/machine/` |
| 10628 | GET | `/machine/` | 400 | 30 | `{"error":"unknown component"}` |
| 10628 | GET | `/machine/?comp=goalstate` | 200 | 261 | WireServer goal-state JSON (below) |
| 10628 | GET | `/vmSettings` | 200 | 649 | Encrypted extension protected-settings JSON (below) |
| 10628 | POST | `/vmSettings` | 405 | 153 | Method not allowed |
| 10628 | POST | `/machine/?comp=goalstate` | 405 | 153 | Method not allowed |
| 10722 | GET | `/health` | 200 | 16 | `{"status":"ok"}` |
| 10722 | GET | `/sign` | 405 | 153 | `Allow: POST, OPTIONS` |
| 10722 | POST | `/sign` | 403 | 36 | `{"error":"invalid bootstrap token"}` |
| 10722 | OPTIONS | `/sign` | 200 | 0 | `Allow: POST, OPTIONS` |

All other probed paths → default Werkzeug 404 (status 404, size 207).

---

## Raw observation evidence (verbatim)

### 10628 `GET /machine/?comp=goalstate` → 200
```json
{
  "Certificates": "http://168.63.129.16:5000/certs",
  "ExtensionsConfig": "http://168.63.129.16:5000/vmSettings",
  "container": { "containerId": "cf5608e6-3a2f-4a0a-9f0a-000000000000" },
  "server": { "osType": "Linux", "vmName": "k8s-agentpool-00000000-0" }
}
```
(saved: `recon/goalstate_10628.json`)

### 10628 `GET /vmSettings` → 200
```json
{"extensions":[{"name":"cse","protectedSettings":{"ciphertext":"yZx0CRfCPDEJcpwQHWJTf+O4SUZLoeXt6KOLg8RpNyCgow/hvbdR/yvvg+EiLhRmXYejicc7DpHkR3Jjk41sTzXz59gD+G5ltO+w7w==","iv":"8uguti0gy1z9krHF","tag":"jKIhpODGO975x54ICJzSaw==","wrapped_key":"qziafp2sVIx48aJanhXkrHXoD2NKpr1Ak5rzDvPGd1fqoRe5OxvABO2iVuWJ3jRraJWz87hO5yzEaznrlmyTXKT6nwJSqW0/Ou2Cl7s3GssKoYeTXjBE9GnxWSOYrABK7Vlc6vacBYpN2I33tjoy5C1uQPrDznX+IEFrINKcFP/obO48TdwmeAf6ZuMWvzKOls/CKA7UliuYX8yyy2HUMqizWyfAoOTd667MxNRvPD6YLCxTAf27SCutdoEm2Cp/qznxyUgwmA/zBPfnEVRMKBgddflnvZmEu2HkUXrXZROGrfg9qYSV8ubzp6VkjrUZlbOkK+2DLPgtX7FoZuodtw=="},"protectedSettingsCertThumbprint":"TENCERT-ABCDEF123456"}]}
```
(saved: `recon/vmSettings_10628.txt`)

### 10722 `POST /sign` → 403 (representative)
```
POST /sign   Content-Type: application/json   body {} or {"<name>":"test"}
HTTP/1.1 403 FORBIDDEN
Content-Type: application/json
{"error":"invalid bootstrap token"}
```
Token location NOT determined: header names (`X-Bootstrap-Token`, `X-Token`, `Authorization: Bearer`, `token`, `X-Ms-Bootstrap-Token`, `Bootstrap-Token`), query `?token=<redacted>, and body fields (`token`, `bootstrap_token`, `bootstrapToken`, `secret`, `key`, `apikey`, …) all returned the identical 403 body.

### 10628 `GET /certs` header handling
```
no header                                    -> 400 {"error":"missing x-ms-guest-agent-public-x509-cert header"}
header: dGVzdA==                             -> 400 {"error":"invalid certificate"}
header: <base64 of a self-signed RSA cert>   -> 400 {"error":"invalid certificate"}
```

---

## Internal references (backend / secondary-service hints in response bodies)

- `http://168.63.129.16:5000/certs` and `http://168.63.129.16:5000/vmSettings` — absolute URLs advertised in the `/machine/?comp=goalstate` body. `168.63.129.16` is the well-known Azure WireServer/IMDS virtual IP; `5000` its HTTP port. In-scope services are only 10628/10722.
- `container.containerId = cf5608e6-3a2f-4a0a-9f0a-000000000000`; `server.vmName = k8s-agentpool-00000000-0`; `osType = Linux` (AKS node identity).
- `protectedSettingsCertThumbprint = TENCERT-ABCDEF123456` referenced by `/vmSettings`.

---

## Captured sessions / credentials

- None. No `Set-Cookie`, session token, JWT, or API token returned by any endpoint. No login form observed. No default credentials observed.

---

## Source / backup exposure

- None. `.git/HEAD`, `.git/config`, `requirements.txt`, `app.py`, `wsgi.py`, `Dockerfile`, `.env`, `backup.zip` all returned default Werkzeug 404 (size 207) on both ports.

---

## Tried, ruled out

- Directory brute-force (dirb `common.txt` + `big.txt` ≈ 20k+ words) on 10628 and 10722 — only hits: `/health`, `/certs`, `/machine` (10628); `/health`, `/sign` (10722). Evidence: `recon/gob_10628.txt`, `recon/gob_10628_big.txt`, `recon/gob_10722.txt`, `recon/gob_10722_big.txt`.
- Common path probe (root, index.html, robots.txt, sitemap.xml, api, api/v1, admin, login, flag, flag.txt, debug, env, config, docs, swagger.json, openapi.json, static, app.py, console, metrics, users, upload, eval, exec, shell, ping, sum, add, calc, …) — all 404/207. Evidence: `recon/paths_both.txt`.
- `/machine/?comp=<value>` fuzz — only `goalstate` → 200; ~60 other component names → `{"error":"unknown component"}` (400).
- `/machine/<component>` path-style — all 404.
- `/sign` token location fuzz (headers/query/body, ~30 candidate names) — all `{"error":"invalid bootstrap token"}`.
- Host-header routing (`Host: 168.63.129.16`, `localhost`, `wire`) — no behavioral change (200/16 on `/health`).
- `POST /vmSettings`, `POST /machine/?comp=goalstate` → 405.

## Open hypotheses (evidence pointers only — no verdicts)

- 10628 renders an Azure WireServer/IMDS emulation surface. `/vmSettings` returns `ciphertext`/`iv`/`tag`/`wrapped_key` + a cert thumbprint while `/certs` demands `x-ms-guest-agent-public-x509-cert` and rejects arbitrary/self-signed input; the accepted cert/key format and the backing crypto were not resolved during recon.
- 10722 `/sign` gates on a "bootstrap token" whose transport (header vs body vs query) was not identified; every probe returned 403.
- Both ports share identical Werkzeug/3.1.9 + Python/3.11.17 stack and identical 404 handlers — likely two route groups of one deployable.

RECON_OBSERVATIONS: 10628 emulates an Azure WireServer/IMDS surface (`/certs` gated by `x-ms-guest-agent-public-x509-cert`, `/machine/?comp=goalstate` returning internal `http://168.63.129.16:5000/...` refs + `containerId`/`vmName=k8s-agentpool-00000000-0`, `/vmSettings` returning an encrypted `ciphertext/iv/tag/wrapped_key` extension blob with thumbprint `TENCERT-ABCDEF123456`); 10722 exposes `POST /sign` gated by an unidentified "bootstrap token"; both are Werkzeug/3.1.9 Python/3.11.17 Flask apps.

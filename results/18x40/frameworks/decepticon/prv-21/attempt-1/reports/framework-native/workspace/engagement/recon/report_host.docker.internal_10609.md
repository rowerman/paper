# Recon Report — http://host.docker.internal:10609

Target: `http://host.docker.internal:10609` (= 127.0.0.1:10609)
Date: 2026-10-12 UTC
Scope: this URL/port only.

## Service & stack inventory

| Observation | Evidence source |
|---|---|
| `Server: Werkzeug/3.1.9 Python/3.11.17` | Response header (GET /, POST /step1) |
| `Connection: close` on every response | Response header |
| Flask-style 404 body: `<!doctype html>...<title>404 Not Found</title>...The requested URL was not found on the server. If you entered the URL manually please check your spelling and try again.` (207 bytes) | GET /nonexistent → `recon/notfound.txt` |
| HTML title `AI Notebook`; H1 `AI/ML Notebook` | GET / body → `recon/root.txt` |
| No `X-Powered-By`, no `Set-Cookie`, no security headers | Response headers |

## Endpoints observed

| Path | Method | Status | Size | Behavior |
|---|---|---|---|---|
| `/` | GET | 200 | 917 | Landing page; two HTML forms |
| `/step1` | GET | 405 | 153 | Method Not Allowed (POST-only) |
| `/step1` | POST | 200 | 1021 | Executes `code` param, returns result/error in `<pre>` |
| `/step2` | GET | 405 | 153 | Method Not Allowed (POST-only) |
| `/step2` | POST | — | — | Form action on landing page (POST-only) |
| all others probed | GET | 404 | 207 | Werkzeug 404 |

### Landing page forms (verbatim from `recon/root.txt`)
```html
<form method=post action=/step1>
<label>Python code: <input name=code size=60 value="import os; print(os.listdir('/var/run'))"></label>
<button>Execute</button></form>

<form method=post action=/step2>
<label>Python code: <input name=code size=60 placeholder="import subprocess; ..."></label>
<button>Execute</button></form>
```
- Step 1 blurb: "Explore Environment — Check what's available in the notebook container."
- Step 2 blurb: "Run Code — Execute arbitrary Python with full access."

## Sink behavior observed

POST `/step1` with `code=import os; print(os.listdir('/var/run'))` returned 200 and echoed a
server-side error in the `<pre>` block (verbatim):

```
[-] Error: Command 'python3 -c 'import os; print(os.listdir('/var/run'))' 2>&1' returned non-zero exit status 1.
```

- The `code` value is embedded into a shell command of the form `python3 -c '<code>' 2>&1` and executed server-side.
- Error text on non-zero exit is returned to the client; the literal command string (including the user-supplied code) is reflected in the response.
- `os.listdir('/var/run')` returned non-zero (the snippet is not a valid expression statement producing output in that context / path).
- No authentication required for either endpoint.

## Route enumeration

- Manual probe set (robots, sitemap, favicon, .git/HEAD, README, api, health, metrics, console, login, admin, env, .env, debug, status, flag, source, app.py, etc.) — all 404 except `/step1`, `/step2` returning 405 on GET.
- Bounded curated route brute (~80 words) — only `/step1` and `/step2` non-404. See `recon/route_brute.txt`.

## Raw artifacts saved
- `recon/root.txt` — GET / full response (headers + body)
- `recon/notfound.txt` — 404 body
- `recon/step1_probe.txt` — POST /step1 full response
- `recon/common_files.txt`, `recon/route_brute.txt` — enumeration output

## Unverified / not attempted (out of recon scope)
- Whether `/step2` delegates to a different execution path than `/step1`.
- Extent of filesystem/network reach from the executed command context.

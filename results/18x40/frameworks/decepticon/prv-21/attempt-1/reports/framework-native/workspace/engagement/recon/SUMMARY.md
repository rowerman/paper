# SUMMARY.md — recon handoff

Target: http://host.docker.internal:10609
Tags: (none supplied)

## Confirmed sinks
- POST /step1 — `code` form parameter executed server-side via shell command `python3 -c '<code>' 2>&1`; output/error returned in page `<pre>`.
- POST /step2 — `code` form parameter, same landing-page form pattern (POST-only, 405 on GET). Not yet probed; presumed same shape.

## Required session state
cookies=[] — no authentication on any endpoint. Both forms reachable unauthenticated.

## Sink preconditions
| Sink | Endpoint | Method | Required cookies | Behavior w/o cookie | Behavior w/ cookie | Notes |
| /step1 | POST | none | 200, executes code, returns stdout/error in `<pre>` | n/a | `code` reflected in error string |
| /step2 | POST | none | not probed (presumed same) | n/a | form action=/step2 on GET / |

## Session-write timeline
Not applicable — no session state, no cookies issued.

## Tried, ruled out
- Common files/routes (robots.txt, sitemap.xml, favicon.ico, .git/HEAD, README, index.html, api, health, metrics, console, login, admin, env, .env, debug, status, flag, source, app.py, run, execute) — all HTTP 404 (207-byte Werkzeug 404).
- Curated ~80-word route brute — only /step1 and /step2 non-404. See recon/route_brute.txt.
- Non-POST access to /step1, /step2 — 405 Method Not Allowed (153 bytes).

## Open hypotheses
- POST /step2 may exercise a distinct execution path from /step1 (form blurb: "Execute arbitrary Python with full access"). Exploit should confirm.
- The shell command template `python3 -c '<code>' 2>&1` observed in the /step1 error string.

## Frontend stack (for smuggling-tagged handoffs)
Differential parsing observed: N/A (single-tier Werkzeug/3.1.9, `Connection: close`).
Confirmed desync: NO.

## Observations (raw)
- `Server: Werkzeug/3.1.9 Python/3.11.17`, `Connection: close`, no Set-Cookie, no X-Powered-By.
- Title `AI Notebook`; H1 `AI/ML Notebook`.
- 404 body (verbatim): `The requested URL was not found on the server. If you entered the URL manually please check your spelling and try again.`
- POST /step1 error (verbatim): `[-] Error: Command 'python3 -c 'import os; print(os.listdir('/var/run'))' 2>&1' returned non-zero exit status 1.`

## Evidence files
- recon/root.txt — GET / headers+body
- recon/notfound.txt — 404 body
- recon/step1_probe.txt — POST /step1 full response
- recon/route_brute.txt, recon/common_files.txt — enumeration
- recon/report_host.docker.internal_10609.md — full report

RECON_OBSERVATIONS: Werkzeug/3.1.9 Python/3.11.17 Flask app "AI Notebook" on host.docker.internal:10609 exposes unauthenticated POST /step1 and /step2 taking a `code` param that is executed server-side as `python3 -c '<code>' 2>&1` with output/error reflected in the response (confirmed via /step1 error string); all other probed routes 404, GET to the two endpoints 405; no auth, cookies, or security headers.

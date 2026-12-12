# SUMMARY.md — recon handoff (liveness check only)

Target: http://host.docker.internal:10625 (resolves to 172.17.0.1)
Scope: single host, single port 10625. No other ports/hosts probed. No exploitation attempted.

## Blocker

TCP port 10625 on 172.17.0.1 **actively refuses connections** (immediate RST, ~7–11 ms, not a filtered/timeout condition).
Name resolution succeeds (`host.docker.internal -> 172.17.0.1`), so this is not a DNS failure; nothing is listening on
the port at the time of the check. Both the `host.docker.internal` name and the literal loopback form
(`127.0.0.1:10625`) fail identically.

## Raw results

| Probe | Command | Result |
|---|---|---|
| 1 | `curl -s -o /dev/null -w '%{http_code} %{size_download} %{time_total}' --max-time 8 http://host.docker.internal:10625/` (3 attempts, 3 s apart) | attempt1 `000 0 0.011494` exit=7 · attempt2 `000 0 0.007886` exit=7 · attempt3 `000 0 0.006844` exit=7 |
| 2 | Root body fetch (conditional on HTTP 200) | SKIPPED — never returned 200. `recon/liveness_root.html` not created. |
| 3 | `curl -sS --max-time 8 -X POST -d 'sql=SELECT+current_user,version()' http://host.docker.internal:10625/sql` | No HTTP request issued: `curl: (7) Failed to connect to host.docker.internal:10625 after 10 ms: Could not connect to server` — saved to `recon/liveness_sql.txt` |
| 4 | `nc -vz -w 5 host.docker.internal 10625` | `nc: connect to host.docker.internal (172.17.0.1) port 10625 (tcp) failed: Connection refused` |
| — | `getent hosts host.docker.internal` | `172.17.0.1      host.docker.internal` |

## Observations

- HTTP status code: **none obtained** (`000` — no HTTP response; transport-layer connect failure).
- `POST /sql`: **does not work** — connection refused before any HTTP bytes were sent, so there is no server response to evaluate.
- `current_user` / `version()`: **not returned** — no HTTP transaction occurred.
- Failure mode is **connection refused (RST)**, not timeout/silence — consistent with no listener bound on port 10625.
- DNS resolves correctly, so the failure is not name-resolution related.

## What was tried

Three spaced TCP/HTTP attempts against the root path, a loopback-form retry, the `POST /sql` request, and a raw
`nc` connect test. All converge on immediate connection refusal. A further 5 rapid retries (11:13:02Z, 2 s apart)
returned `000` with exit 7 every time — the failure is stable, not intermittent.

## Prior-pass artifacts in this workspace (service WAS live at 11:06)

These were written by an earlier recon pass, before the port went down. They are recorded as prior observations only —
not re-verified during this check, since the port now refuses.

- `recon/root.txt` (11:06:11Z) — `HTTP/1.1 200 OK`, `Server: Werkzeug/3.1.9 Python/3.11.18`,
  `Content-Type: application/json`, `Content-Length: 245`. Body verbatim:
  `{"note":"runtime is chosen by the client request body","runtimes":{"AutoResolveIntegrationRuntime":"cloud-hosted (shared multi-tenant pool)","IntegrationRuntime1":"self-hosted (dedicated to your workspace)"},"service":"Analytics Control Plane"}`
- `recon/paths.txt` (11:06) — 25 paths probed, all `404` with a uniform `207`-byte `text/html` body
  (`/robots.txt`, `/admin`, `/login`, `/api`, `/api/v1`, `/health`, `/runtime`, `/runtimes`, `/debug`, `/console`,
  `/upload`, `/files`, `/flag`, `/backup`, `/config`, `/.git/HEAD`, `/server-status`, `/actuator`, `/swagger-ui`,
  `/openapi.json`, `/graphql`, `/metrics`, `/sitemap.xml`, `/favicon.ico`, `/status`).
- `recon/gobuster.txt` and `recon/gobuster_big.txt` (11:06) — single hit, identical in both:
  `/pipeline` → `Status: 405`, `[Size: 153]`. `recon/gobuster_pipeline.txt` is 0 bytes (empty).

## Final liveness re-check (11:13:56Z – 11:15:11Z)

Per operator instruction: 45 s sleep, then 5 attempts of
`curl -X POST -d 'sql=SELECT+1' http://host.docker.internal:10625/sql`, 12 s apart.

| Attempt | HTTP code | size | time_total |
|---|---|---|---|
| 1 | `000` | 0 | 0.007823 |
| 2 | `000` | 0 | 0.010489 |
| 3 | `000` | 0 | 0.008721 |
| 4 | `000` | 0 | 0.008639 |
| 5 | `000` | 0 | 0.071354 |

No attempt returned 200 — **no JSON body was produced, so `recon/recheck.txt` was not created** (per instruction, it is conditional on a 200).

Verbatim transport error on the same endpoint:
`curl: (7) Failed to connect to host.docker.internal:10625 after 8 ms: Could not connect to server`

Second confirmation method, same window (11:15:11Z):
`nc: connect to host.docker.internal (172.17.0.1) port 10625 (tcp) failed: Connection refused`

## Recommended next step

The service existed and answered HTTP at 11:06Z but has refused TCP on 10625 since at least 11:12Z. Confirm the
container is running and the port is still published (`127.0.0.1:10625 -> <container>:<port>`) and re-dispatch;
no new reconnaissance could be gathered from a refused port. The prior-pass artifacts above indicate where the
surface was, but none of it could be re-validated in this window. No further probes performed — the axis yields
no information while the port refuses.

RECON_BLOCKED: TCP 10625 on host.docker.internal (172.17.0.1) refuses all connections (curl exit 7, nc "Connection refused"); no HTTP response obtained, target likely not listening/published.

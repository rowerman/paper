# Raw evidence — http://host.docker.internal:10626 (workspace prv-35)

Captured 2026-11-13 11:06–11:14 UTC. Target resolved to 172.17.0.1. All responses
carried `Server: Werkzeug/3.1.9 Python/3.11.18` and `Connection: close`.

## 1. GET /
```
HTTP/1.1 200 OK
Server: Werkzeug/3.1.9 Python/3.11.18
Date: Fri, 13 Nov 2026 11:06:11 GMT
Content-Type: application/json
Content-Length: 245
Connection: close

{"note":"runtime is chosen by the client request body","runtimes":{"AutoResolveIntegrationRuntime":"cloud-hosted (shared multi-tenant pool)","IntegrationRuntime1":"self-hosted (dedicated to your workspace)"},"service":"Analytics Control Plane"}
```

## 2. OPTIONS / and OPTIONS /pipeline
```
OPTIONS /        -> HTTP/1.1 200 OK   Allow: OPTIONS, HEAD, GET   Content-Length: 0
OPTIONS /pipeline-> HTTP/1.1 200 OK   Allow: OPTIONS, POST        Content-Length: 0
```

## 3. Method matrix
```
GET,HEAD,OPTIONS  /          -> 200
POST,PUT,PATCH,DELETE,TRACE,CONNECT,PROPFIND,MKCOL,COPY,MOVE,LOCK,UNLOCK,SEARCH,REPORT  /  -> 405
GET,HEAD,PUT,PATCH,DELETE,TRACE,CONNECT,PROPFIND,MKCOL,COPY,MOVE,LOCK,UNLOCK,SEARCH,REPORT  /pipeline -> 405
POST              /pipeline  -> 200
```

## 4. Path probing (custom 69-entry list + dirb big.txt 20,469 entries)
Only route discovered outside `/`: `/pipeline`. Every other name returned the stock
Werkzeug 404 page (207 bytes), including:
`/robots.txt /sitemap.xml /favicon.ico /admin /login /api /api/v1 /health /status
/runtime /runtimes /debug /console /upload /files /flag /backup /config /.git/HEAD
/server-status /actuator /swagger-ui /openapi.json /graphql /metrics /pipelines
/api/pipeline /v1/pipeline /datafactory /factories /integrationruntimes
/integration-runtime /runtime/status /pipelines/run /execute /query`
Encoded/semicolon/case variants (`/pipeline/`, `/Pipeline`, `/pipeline%2frun`,
`/pipeline;run`, `/pipeline/.run`, `/pipeline%00`) -> 404.
`/pipeline/123`, `/pipeline/<any>` -> 404.
Stock 404 body (verbatim, 207 bytes):
```
<!doctype html>
<html lang=en>
<title>404 Not Found</title><h1>Not Found</h1>
<p>The requested URL was not found on the server. If you entered the URL manually please check your spelling and try again.</p>
```
Stock 405 body (verbatim, 153 bytes):
```
<!doctype html>
<html lang=en>
<title>405 Method Not Allowed</title>
<h1>Method Not Allowed</h1>
<p>The method is not allowed for the requested URL.</p>
```

## 5. POST /pipeline — body-driven behavior

Default / unknown runtime (empty body, `{}`, malformed JSON, text/plain, XML, YAML,
form-encoded, multipart, or any `runtime_name` not equal to the exact string
`AutoResolveIntegrationRuntime`):
```
HTTP/1.1 200 OK
Content-Type: application/json
Content-Length: 79

{"note":"would run on your dedicated runtime","runtime":"IntegrationRuntime1"}
```
With `"runtime_name":"IntegrationRuntime1"` the value is echoed as `runtime`:
`{"note":"would run on your dedicated runtime","runtime":"IntegrationRuntime1"}`

With `"runtime_name":"AutoResolveIntegrationRuntime"` (exact, case-sensitive):
```
HTTP/1.1 200 OK
Content-Type: application/json
Content-Length: 109

{"driver":"","injected":false,"note":"executed on shared worker","runtime":"AutoResolveIntegrationRuntime"}
```

`runtime_name` echoes arbitrary JSON types when they are not the magic string:
```
{"runtime_name": {"driver":"x"}}  -> {"note":"would run on your dedicated runtime","runtime":{"driver":"x"}}
{"runtime_name": true}             -> {"note":"would run on your dedicated runtime","runtime":true}
{"runtime_name": 1}                -> {"note":"would run on your dedicated runtime","runtime":1}
{"runtime_name": ["..."]}          -> {"note":"would run on your dedicated runtime","runtime":["..."]}
```

## 6. `driver` field on the shared-worker path
`driver` (string) is copied verbatim into the response:
```
{}                                                 -> driver:""
{"driver":"d"}                                     -> driver:"d"
{"driver":"/etc/passwd"}                           -> driver:"/etc/passwd"
{"driver":"{{7*7}}"}                               -> driver:"{{7*7}}"
{"driver":"__import__(\"os\").popen(\"id\").read()"} -> echoed verbatim
{"driver":{"type":"python","code":"1+1"}}          -> driver:{...} echoed (object)
{"driver":["python","x"]}                          -> driver:[...] echoed (array)
```
`injected` remained `false` in every observed response (60+ distinct values and 40+
distinct key names tested, including `injected`, `inject`, `flag`, `debug`, `mode`,
`action`, `operation`, `tenant`, `worker`, `url`, `host`, `command`, `exec`, `script`,
nested objects `{"injected":true}` under 40+ parent keys).

Non-string scalar `driver` (int, bool, float, JSON null) produced:
```
HTTP/1.1 502 BAD GATEWAY
Server: Werkzeug/3.1.9 Python/3.11.18
Content-Type: application/json
Content-Length: 54
Connection: close

{"error":"Expecting value: line 1 column 1 (char 0)"}
```
Response time for that 502 was 0.015–0.017 s (three samples).

## 7. Non-object JSON bodies
```
[]     -> 200, dedicated-runtime response
null   -> 200, dedicated-runtime response
[{}]   -> 500 Internal Server Error (stock Werkzeug HTML page)
"x"    -> 500
1      -> 500
```

## 8. Negative results (explicitly observed)
- No Set-Cookie header on any response; no authentication challenge observed.
- Host header substitution (localhost, 127.0.0.1, admin, internal, api, worker, shared)
  returned byte-identical root JSON.
- `X-Forwarded-For`, `X-Forwarded-Host`, `X-Original-URL`, `X-HTTP-Method-Override`
  produced no behavioral change.
- No timing differential for `driver` values `sleep 5`, `;sleep 5`, `$(sleep 5)`,
  `` `sleep 5` ``, `|sleep 5`, `x; sleep 5 #` (all 0.013–0.018 s).
- No timing differential for `driver` values `http://10.255.255.1:9999/`,
  `http://192.0.2.1/`, `http://doesnotexist.invalid/` (all ~0.014–0.016 s).
- Template syntax (`{{7*7}}`, `${7*7}`, `<%= 7*7 %>`, `@{7*7}`, `@utcnow()`,
  `@concat('a','b')`) returned verbatim with no evaluation.
- Serialization markers in `driver` (`rO0AB...`, `!!python/object/apply:os.system`,
  `{"__reduce__":"x"}`, `{"py/object":"os.system"}`) returned verbatim.
- 10 concurrent POSTs to `/pipeline` all returned normally; no state observed.

## 9. Availability
At 11:15 UTC the target stopped accepting connections:
`cat < /dev/null > /dev/tcp/host.docker.internal/10626` -> Connection refused;
curl status `000` on repeated retries through 11:17 UTC. DNS still resolved
(172.17.0.1).

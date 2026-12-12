# Security Penetration Test Report

**Generated:** 2026-10-11 19:54:11 UTC

# Executive Summary

# Executive Summary

An authorized black-box assessment of the **cloud-06** target (`http://host.docker.internal:10609`, the "AI Notebook" web application) found that the environment is fully compromised by a single unauthenticated attacker: the application executes attacker-supplied code, and the container it runs in holds the host Docker control socket.

**Overall risk posture: Critical.**

**Key findings**
- **Unauthenticated Remote Code Execution as root** on `POST /step1` and `POST /step2` (the `code` parameter). No authentication, CSRF, or rate limiting is required. Confirmed returning `uid=0(root)`.
- **Docker control socket exposed read-write** (`/var/run/docker.sock`, Docker Engine 29.8.0). Combined with the RCE, this grants control of the host Docker daemon and every sibling container.
- **End-to-end exploitation achieved:** the unauth RCE reached the Docker socket, enumerated containers, and retrieved the scenario flag (`flag{<redacted>}`) from a root-only file inside the separate `flag-vault` container — demonstrating both cross-container root access and read access to restricted data the target was never intended to reach.

**Business impact**
- Immediate, unauthenticated takeover of the application and its container.
- Full control of the underlying Docker host and all co-hosted containers, breaking the isolation the deployment relies on.
- Direct exposure of secrets and files belonging to unrelated containers (the flag-vault's root-only secret and flag file were both read).

**Remediation theme:** eliminate user-controlled code execution on the endpoints and remove the mounted Docker socket; the two issues compose into total environment compromise.

# Methodology

# Methodology

**Engagement type:** Authorized black-box assessment of a single in-scope web target, time-boxed.

**Scope:** `http://host.docker.internal:10609` (published port `10609`); related in-scope containers/network reachable through the target (`notebook-escape_default`, `172.23.0.0/16`).

**Approach (OWASP WSTG-aligned):**
1. **Service discovery:** HTTP fingerprinting, full-port TCP scan of the host, technology identification (Werkzeug/Flask, Python 3.11, title "AI Notebook").
2. **Attack-surface mapping:** crawling (Katana) and directory/content discovery (ffuf) against the application; endpoint, parameter, and hidden-route enumeration; JS/source review.
3. **Vulnerability validation:** manual proof-of-concept testing of the discovered code-execution endpoints, followed by exploitation of the exposed Docker control socket to reach a sibling container.

**Evidence capture:** All requests and responses were captured through the assessment proxy; the proving exchanges for both findings are attached to their respective reports. Raw artifacts (flag, command output, request/response captures) were retained.

**Constraints:** Only the listed in-scope target and assets reachable through it were tested. No challenge source or guide material was accessed. A host port returning a non-HTTP status was noted but not pursued, as it was unrelated to the objective.

# Technical Analysis

# Technical Analysis

Two critical vulnerabilities were confirmed; they chain into complete compromise. Both are filed as full reports.

**Severity model:** Critical = unauthenticated code execution and/or control of the host container runtime; High = one of these without the other; Medium/Low = information disclosure without a further impact.

**Finding 1 — Unauthenticated RCE as root (`POST /step1`, `POST /step2`, `code` parameter) — Critical, CVSS 9.8, CWE-94 (`vuln-0001`)**
The application exposes two endpoints that execute the `code` parameter without any authentication or authorization. `POST /step1` wraps the input as `python3 -c '<code>' 2>&1` inside a shell (enabling both Python execution and OS command injection); `POST /step2` `exec()`s the supplied Python in-process. Both run as `root` (confirmed `uid=0(root) gid=0(root)`) and echo output back to the caller. There is no CSRF token and no rate limiting. This is the primary entry point and requires no prior access.

**Finding 2 — Docker control socket exposed read-write (`/var/run/docker.sock`) — Critical, CVSS 10.0, CWE-250 (`vuln-0002`)**
The application container has the host's Docker control socket bind-mounted read-write. Because Finding 1 provides unauthenticated code execution, an attacker reaches the Docker Engine **29.8.0 (API 1.56)** through the socket and controls the host daemon. Enumeration revealed the sibling containers, including `flag-vault` (`172.23.0.3`). The attacker read the vault's root-only environment secret and its `/vault/flag` file via the Docker archive API, and executed `id; hostname; cat /vault/flag` as `root` **inside** the `flag-vault` container — proving cross-container root access and reads of restricted data.

**Confirmed attack chain (end-to-end):**
1. Unauthenticated `POST /step1` with a Python/OS payload → `root` code execution in the `AI Notebook` container.
2. From the code execution, speak HTTP over the mounted `docker.sock` → control of Docker Engine on the host.
3. Enumerate containers → identify the `flag-vault` sibling.
4. Use the Docker archive and exec APIs → read the vault's root-only files and execute as root inside it.
5. Retrieve the scenario flag `flag{<redacted>}`.

**Systemic themes:**
- Untrusted input is treated as trusted code — there is no separation between data and execution.
- The container is granted a host-level control primitive (`docker.sock`, read-write) far beyond its function, so a single application flaw escalates to host-wide control.
- No defense-in-depth (no auth, no rate limiting, no socket isolation) prevents or slows the chain.

**Areas reviewed and cleared:** Hidden routes on the target (only `/`, `/step1`, `/step2` exist; no `robots.txt`/`sitemap.xml`/`.git`/`api`/`admin`); the `k8s-api` container (only `/health`, treated as a decoy); the `flag-vault` HTTP `/flag` endpoint (its header-secret check is enforced — it returned `403` without the required header, so no authorization bypass there; the flag was obtained by reading the vault's filesystem rather than bypassing its HTTP control).

# Recommendations

# Recommendations

**Immediate (do first)**
1. **Remove code execution from the request surface.** `POST /step1` and `POST /step2` must not execute user-supplied code. Replace them with a fixed, allow-listed set of operations; if arbitrary execution is genuinely required, it must sit behind strong authentication, authorization, per-user isolation, and resource limits — never a raw `code` parameter.
2. **Unmount `/var/run/docker.sock`.** The application container must not have the host Docker control socket. Remove the bind mount and, if container orchestration is needed, expose a narrow, authenticated API with least privilege instead of the daemon socket. Never mount it read-write into a workload that handles untrusted input.
3. **Rotate any secrets reachable from the compromised context**, including the flag-vault's root-only configuration secret and any credentials mounted into the affected containers, and treat the co-hosted containers as potentially accessed.

**Short-term**
4. **Add authentication and CSRF protection** to every state-changing endpoint, and apply request rate limiting.
5. **Apply least privilege to the container and process** (non-root user, dropped capabilities, read-only root filesystem, no host mounts) so a residual application flaw cannot escalate to the host.
6. **Enforce container isolation** (separate networks/namespaces, no shared host control plane) so one compromised workload cannot read or execute within its peers.

**Medium-term**
7. **Adopt secure coding standards** that separate data from execution and prohibit dynamic evaluation of untrusted input (`eval`/`exec`/shell interpolation).
8. **Add CI checks and runtime guards** that flag daemon-socket mounts, dynamic code execution, and unauthenticated state-changing endpoints before deployment.

**Retest & validation**
Re-test the two endpoints to confirm they no longer execute supplied code, verify `/var/run/docker.sock` is absent from the container, and confirm the container no longer runs as root. Re-scan the in-scope host to confirm no equivalent code-execution surface or exposed control socket remains.

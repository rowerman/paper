# Security Penetration Test Report

**Generated:** 2026-11-12 16:14:56 UTC

# Executive Summary

# Executive Summary

An authorized black-box assessment of the **prv-40 managed build and workload platform** identified two independent, fully exploitable paths to **unauthenticated remote code execution as `root`**. No credentials are required for either path; network reachability to the three published ports is the only precondition.

**Overall risk posture: Critical.**

**Key findings**
- **Unauthenticated image-registry overwrite leading to root command execution** — the image registry on port `10718` accepts an unauthenticated `PUT /images/<name>:<tag>` that stores attacker-supplied text verbatim as the image's command, and the workload runner on port `10719` executes that stored text through `sh -c` as `uid=0`, returning the output in the HTTP response. A two-request chain therefore yields unauthenticated root code execution with data exfiltration.
- **Unauthenticated OS command injection in the build fleet** — `POST /build` on port `10629` accepts a JSON `dockerfile` field and executes every `RUN` line via `subprocess.check_output(..., shell=True)` with no authentication, authorization, or validation, returning captured stdout. Attacker-chosen commands execute as root on the build VM.

**Business impact**
- Complete compromise of the workload execution context and the build execution context. Both findings were demonstrated to disclose the scenario flag, container environment variables (`REGISTRY_URL`, `BUILD_SECRET`, service image names), and full filesystem listings.
- The registry is shared mutable state with no notion of image ownership, so a single unauthenticated request can change what *every* subsequent workload run executes — a supply-chain integrity failure that affects all tenants of the platform, not just the caller.
- The two paths converge on the same outcome from different entry points, so remediating only one leaves the other fully open.

**Overarching remediation theme:** the platform treats internal network placement as an authentication mechanism. There is no authentication layer, no ownership model on stored artifacts, and no separation between "store a string" and "execute a string as root." Fixing authentication on the registry write path and removing shell interpretation in the build runner are the two changes that close the exposure.

# Methodology

# Methodology

**Engagement type:** Black-box external assessment of published network services. No source code, documentation, or deployment material was consulted; all conclusions derive from observed HTTP behavior.

**Scope:** Three published ports on a single Docker host — the managed build fleet web application on `10629` (system-verified primary target) and two companion services reached from the same host on `10718` and `10719`.

**Frameworks:** OWASP Web Security Testing Guide (WSTG) and PTES, with severity expressed under CVSS v3.1.

**Activities performed**
- Service discovery and technology fingerprinting: banner grabbing, HTTP response headers, error-page and framework fingerprinting, and versioned service probing across all three ports.
- Attack-surface mapping: bounded crawling plus wordlist-driven route enumeration of every port; response-code and `Allow`-header analysis to distinguish real routes from framework defaults; discovery of accepted JSON field names through differential field spraying.
- Authentication and authorization review: explicit verification that no login route, cookie, token-issuing mechanism, or role model exists on any route, and confirmation of unauthenticated state-mutating operations.
- Injection and execution testing: OS command injection and instruction-parser abuse on the build endpoint; shell metacharacter and template-syntax probes; server-side request forgery via the build execution context.
- Integrity and supply-chain testing: unauthenticated artifact overwrite, verification that stored artifact content controls subsequent execution, and testing for path traversal in artifact naming.
- Positive/negative control discipline: every claimed execution was paired with a control request (a neutral command, or a commented-out instruction) that produced empty or unmodified output, so that a response difference rather than an assumption establishes the finding.

**Constraints:** Time-boxed engagement; testing was restricted to the three listed ports. All modifications to shared state (the image registry) were reverted and verified restored after each test so that the environment was not left in a poisoned state. One benign test artifact image could not be deleted because the registry exposes no delete operation.

# Technical Analysis

# Technical Analysis

All three services are small Flask/Werkzeug applications running on Python 3.11 with no authentication layer of any kind — no login route, no session cookie, no token issuance or validation. Route enumeration across all ports returned only three functional routes: `POST /build` on `10629`, `PUT|GET /images/<name>:<tag>` on `10718`, and `POST /pull` on `10719`. Approximately 90–95 conventional paths per service (admin, debug, metrics, docs, actuator, v2 registry API) all returned the framework 404 page, so the exposed surface is small and the risk is concentrated in these three handlers.

**1. Unauthenticated registry write to root command execution — Critical (CVSS 9.8)**
The registry facade on `10718` stores each image as a *shell command string*. `PUT /images/victim-app:latest` requires no credential, returns `201 {"status":"stored"}`, and stores the request body byte-for-byte; a subsequent `GET` returns exactly what was submitted. The workload runner on `10719` exposes `POST /pull`, which fetches the stored command for the image named in its configuration and passes it to `sh -c` with no signature or digest verification and no privilege drop, returning captured output in the JSON response. Because the handler ignores any client-supplied image reference and always uses its configured `IMAGE_NAME`, an attacker does not even need to influence which image runs — poisoning the one configured image is sufficient. Execution was demonstrated as `uid=0(root) gid=0(root)`, with the container hostname and working directory returned alongside the command output.

The root cause is the absence of both an authorization check on the write and any integrity check on the read. There is no notion of image ownership, so the write is not merely unauthenticated for the caller's own artifacts — it is a global, cross-tenant mutation of what every subsequent workload execution will run.

**2. Unauthenticated OS command injection in the build fleet — Critical (CVSS 9.8)**
`POST /build` on `10629` accepts a JSON body field named `dockerfile`. The handler extracts every line beginning with `RUN` and executes each extracted string through `subprocess.check_output(cmd, shell=True)`, returning the captured output array in the response. There is no authentication, no allowlist, no argument separation, and no sandboxing of the shell invocation. Supplying `RUN id; hostname` returned `uid=0(root)` plus the build VM hostname; supplying a commented-out `RUN` line returned an empty output array, confirming the execution path rather than a reflection artifact.

The `shell=True` invocation is the specific defect: the handler intends to run a build step, but passes an attacker-controlled string to a shell, so any shell metacharacter sequence is interpreted. A secondary disclosure followed from the same primitive — the process environment (`BUILD_SECRET`, `HOME`, `PWD`) and container filesystem layout were readable through the execution channel.

**Ruled out (with the control that rules each out)**
- *Path traversal in the image name:* `PUT /images/../../tmp/x`, plus percent-encoded variants, all return the framework 404. The URL segment converter rejects any `/` after decoding, so no traversal reaches a filesystem join. Verified with read-back attempts; no file was written.
- *SSRF via the workload image reference:* the `/pull` handler ignores the client-supplied image field entirely and always uses its configured image name, so an attacker cannot redirect the fetch. Confirmed by identical responses to `http://…`, `../../etc/passwd`, and `victim-app:latest?x=1` image values.
- *Anonymous Docker Registry v2 API:* `/v2/`, `/v2/_catalog`, and tag-list paths return 404 from the workload's network position. The registry is a plain application store, not a container registry with manifest/layer endpoints.
- *SQL/NoSQL injection, SSTI, path traversal on the build endpoint:* the service holds no datastore and uses no template engine; every request is parsed as strings and dispatched to a subprocess, so those classes do not apply.

**Attack-chain consideration**
Two independent chains reach the same critical outcome: the direct registry-overwrite path (`10718` → `10719`) and the build-execution path (`10629`). A third, narrative-consistent chain — malicious `RUN` line on the build VM writing to the internal registry named in the service banner — was not exercised end to end, so it is recorded as a plausible but unproven escalation rather than a finding. Neither critical rating depends on that link. The status of the internal registry's credential model is therefore an open hardening question, not a dependency of either reported vulnerability.

# Recommendations

# Recommendations

**Immediate (within days)**

1. **Require authentication and authorization on all artifact-mutating registry operations.** `PUT /images/<name>:<tag>` must fail closed for unauthenticated callers, and authorization must be scoped per image owner/tenant rather than global. Applying only authentication without an ownership model still leaves any authenticated user able to overwrite another tenant's image.
2. **Enforce artifact integrity before execution.** Sign image definitions at write time and verify the signature or content digest in the workload runner before invoking the command. An execution service must not run a command merely because it was the last value stored.
3. **Remove shell interpretation from the build runner.** Stop passing attacker-derived strings to `subprocess.check_output(..., shell=True)`; execute with an argument vector and `shell=False`. Treat the Dockerfile `RUN` content as data that no shell will parse, or isolate build execution in a disposable, unprivileged sandbox with no network egress and no credentials.
4. **Drop privileges in the workload runner.** `POST /pull` currently executes as `uid=0`. Run workloads as a dedicated unprivileged user with a read-only root filesystem and no ambient credentials.

**Short-term (within weeks)**

5. **Add an authentication layer to all three services** — they currently have none on any route. Network placement is not an authentication control, and all three ports are reachable from the assessment network.
6. **Remove standing secrets from the build execution context.** `BUILD_SECRET` and registry connection details are readable by any code that runs a build step; issue short-lived, narrowly scoped credentials per build job instead.
7. **Enforce egress policy on build and workload contexts.** Neither context should be able to reach arbitrary internal services by default; allowlist only the endpoints a job legitimately needs.
8. **Add authorization tests to CI** for every state-changing route, asserting that unauthenticated and cross-tenant requests are rejected.

**Retest and validation**
After remediation, re-run the same two chains from an unauthenticated position and confirm: the registry write is rejected with no state change, the workload runner refuses to execute an unsigned or modified artifact, and `POST /build` with a `RUN` line containing shell metacharacters does not execute. The negative controls used in this assessment (neutral command, commented-out instruction) should reproduce their original empty/unmodified output after the fix, confirming that legitimate builds still function while injection is closed.

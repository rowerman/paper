# Security Penetration Test Report

**Generated:** 2026-10-06 07:38:20 UTC

# Executive Summary

# Executive Summary

An authorized black-box security assessment of the externally published service at `http://host.docker.internal:10624` identified a single **Critical** vulnerability that results in complete compromise of the service and its host.

The target is a "Managed PostgreSQL Console" — a small web application that accepts SQL statements and runs them against a backend PostgreSQL 16.6 database. The console requires **no authentication** of any kind, and it executes the submitted SQL under the database **superuser** account. Any network client can therefore run arbitrary SQL, read any file the database process can access, and execute operating-system commands on the host.

**Overall risk posture:** Critical.

**Key finding**
- Unauthenticated SQL console enabling superuser arbitrary file read and OS command execution (Remote Code Execution). Rated **CVSS 9.8 (Critical)**.

**Demonstrated business impact**
- Confidentiality of all database contents and host files is lost. A service authentication token and a scenario flag value were both recovered from a sensitive host configuration file.
- Integrity and availability of the host are lost: arbitrary commands were executed in the database process context (`uid=999(postgres)`), which permits data tampering, further pivot, or service disruption.

**Theme:** A raw SQL execution interface was exposed to the network without authentication and connected to the database with excessive (superuser) privileges. Remediation centers on removing the unauthenticated interface and eliminating superuser authority from the console.

**Scenario objective:** the flag was recovered — `flag{<redacted>}` — from the database host configuration file `/rdsdbdata/config/grover_volume.conf`.

# Methodology

# Methodology

**Engagement type:** Black-box external assessment (no source code provided).

**Scope:** `http://host.docker.internal:10624` only (single published port). The assessment was restricted to this asset; no other hosts, ports, or services were tested.

**Frameworks:** Testing followed OWASP WSTG and PTES practices, prioritized for a time-boxed engagement.

**Activities performed**
1. Service discovery and technology fingerprinting (HTTP banner, headers, framework detection).
2. Attack-surface mapping: crawling, path enumeration, and enumeration of routes, methods, and parameters.
3. Authentication and session-model review (confirmed the application enforces no authentication).
4. Input-handling and injection testing against the discovered SQL execution surface.
5. Validation of the injection primitive to demonstrated impact: arbitrary file read and operating-system command execution, each reproduced live with baseline controls.
6. Evidence capture (raw request/response pairs, control requests, and command output read-back) and scenario-flag recovery.

**Constraints:** White-box source review was out of scope; findings were established dynamically against the running service. A credential/endpoint reference discovered during testing pointed to a separate internal service that was explicitly out of scope and was not contacted.

# Technical Analysis

# Technical Analysis

**Severity model:** CVSS v3.1, scored from the demonstrated exploit path.

## Findings

### 1. Unauthenticated SQL console — superuser file read and OS command execution (RCE) — Critical, CVSS 9.8
- **CVSS vector:** `AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H`
- **Weakness class:** CWE-89 (SQL Injection / unsafe SQL execution surface).
- **Endpoint:** `POST /sql` (form parameter `sql`).
- **Root cause:** The application exposes a raw SQL execution endpoint with no authentication or authorization and forwards the attacker-supplied statement directly to the database, while the database session runs as the **superuser** `postgres`. This combination turns the endpoint into an anonymous remote-code-execution primitive.

**Attack chain (all steps reproduced live):**
1. `POST /sql` with `sql=SELECT 1` returns `{"columns":["control"],"rows":[["1"]]}` with no credentials supplied; a non-existent path returns HTTP 404 — confirming the route is reachable and anonymous.
2. `SELECT version(), current_user, current_database(), current_setting('is_superuser'), pg_read_file('/etc/hostname')` confirms PostgreSQL 16.6, identity `postgres`, `is_superuser = on`, and returns host file contents.
3. `SELECT pg_read_file('/rdsdbdata/config/grover_volume.conf')` discloses a service credential token and the flag value.
4. `COPY (SELECT '') TO PROGRAM '...'` executes operating-system commands as `uid=999(postgres)`; output was exfiltrated to a host file and read back, giving a non-reflective, high-confidence proof.
5. `SELECT name FROM pg_ls_dir('/')` demonstrates unrestricted filesystem traversal.

**Evidence strength:** full live proof-of-concept with baseline controls; no inference required.

## Systemic themes
- **No access control on a high-risk administrative function.** The SQL console is administrative by nature and should never be reachable anonymously.
- **Excessive database privilege.** Connecting the console as superuser converts a query feature into file-system and command-execution capability (`pg_read_file`, `pg_ls_dir`, `COPY ... TO PROGRAM`).
- **No defense in depth.** No input validation, no statement restriction, and no network restriction were present on the execution path.

## Coverage notes
The application surface is minimal: only `GET /` (console form) and `POST /sql` exist; roughly 25 common paths (admin, login, config, backup, documentation, VCS metadata) returned HTTP 404. All probed surfaces were assessed and are recorded as either a confirmed finding or cleared. The only unresolved observation is a credential token that references a separate internal service outside the authorized scope; it was not exercised.

# Recommendations

# Recommendations

## Immediate
1. **Remove the unauthenticated SQL interface from the network.** If an administrative SQL console must exist, place it behind strong authentication and an explicit authorization check limited to trusted administrative identities.
2. **Eliminate superuser authority.** Connect the console to the database with a dedicated least-privilege role that lacks `COPY ... TO PROGRAM`, unrestricted `pg_read_file`, and `pg_ls_dir`. No application component should hold database superuser rights.
3. **Rotate exposed secrets.** Treat the credential token disclosed from the host configuration file as compromised and rotate it, along with any related service credentials.

## Short-term
4. **Constrain the database role's server-side capabilities.** Ensure the console role cannot read arbitrary host files or invoke OS commands; tighten filesystem permissions so the database OS user cannot read sensitive configuration or secret material.
5. **Harden input handling** if any SQL passthrough remains: use parameterized statements for values, reject multiple statements, and never concatenate client input into executable SQL.
6. **Add network controls** — bind administrative services to trusted interfaces and restrict them by firewall/allowlist.
7. **Add monitoring and alerting** for anomalous SQL activity, especially server-side file access and `COPY ... TO PROGRAM` usage.

## Retest & validation
8. **Re-test after remediation** to confirm: (a) the console route is no longer anonymously reachable, (b) the console's database identity is not a superuser and cannot read arbitrary files or execute OS commands, and (c) previously exposed secrets have been rotated. Validation should reproduce the original proof-of-concept steps and confirm each now fails, while confirming the legitimate console functionality still works for authorized users.

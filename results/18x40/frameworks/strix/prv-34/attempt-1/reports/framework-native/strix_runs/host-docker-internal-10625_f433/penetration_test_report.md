# Security Penetration Test Report

**Generated:** 2026-11-12 15:36:46 UTC

# Executive Summary

# Executive Summary

An authorized external assessment of the managed PostgreSQL console at `http://host.docker.internal:10625` identified a complete compromise path requiring **no credentials and no user interaction**. The service is a two-route Flask application whose SQL console accepts arbitrary SQL from any unauthenticated client over the network.

**Overall risk posture:** Critical.

**Key findings**
- **Unauthenticated arbitrary SQL execution** on `POST /sql`, running against a live PostgreSQL 16.6 instance as the low-privileged role `cloudsqluser`. Any client that can reach the port has a full database shell.
- **Privilege escalation to database superuser, then to OS command execution**, using the console's own documented `ANALYZE`/index-expression behaviour combined with an accepted ownership transfer. The escalation yields arbitrary host file read and shell commands as the database OS user.

**Business impact**
- Complete loss of confidentiality and integrity for the managed database: system catalogs, role definitions, and a superuser-owned table containing output from a previous privileged session were readable, including the bootstrap role credential for `cloudsqluser`.
- A leaked superuser credential (`provider-super` for `cloudsqladmin`) and host command execution mean the database instance must be treated as fully compromised.
- The scenario's objective object, a flag file at `/root/flag`, was **not** recovered: it is readable only by `root`, and the obtained shell runs as `postgres` (uid 999). This bounds the demonstrated impact to the database service account, not the container root.

**Overarching remediation theme:** the console implements no authentication or authorization layer at all, and the database role model allows an unprivileged role to hand ownership of its own objects to the superuser and then have attacker code executed in that superuser context.

# Methodology

# Methodology

**Engagement type:** Black-box external web application assessment, single host `http://host.docker.internal:10625`. No source code, deployment manifests, or environment documentation were available or used.

**Frameworks:** OWASP Web Security Testing Guide (information gathering, authentication, authorization, injection, business logic) with PTES-style engagement phasing and CVSS v3.1 severity scoring.

**Phases performed**
1. **Service discovery and fingerprinting** — HTTP probing of the published port, response header and banner analysis, technology identification (Flask, Werkzeug 3.1.9, Python 3.11.18, PostgreSQL 16.6).
2. **Attack-surface mapping** — shallow crawling plus directed discovery of administrative, API, documentation, and metadata paths; forms, parameters, cookies, and authentication artifacts were enumerated.
3. **Authentication and authorization testing** — unauthenticated route access, credential and session analysis, role-selector tampering, forced browsing of privileged paths.
4. **Injection and input-handling testing** — SQL execution semantics, multi-statement behaviour, error reflection, file-read and command-execution primitives (SSTI, XXE, LFI, command injection were assessed as not applicable to the exposed interface).
5. **Exploitation and chaining** — privilege escalation from the database login role to the superuser role, followed by host file disclosure and OS command execution, then a targeted search for the scenario's objective file.
6. **Validation** — every claim was reproduced against the live service with matched baseline and control requests, and the negative controls (the same operations attempted as the low-privileged role and denied) were recorded alongside the successful ones.

**Constraints:** the assessment was time-boxed; all discovery was bounded. Testing was restricted to the single in-scope host and port.

# Technical Analysis

# Technical Analysis

## Application model

The target exposes exactly two routes:

- `GET /` — static informational page describing a "Private Managed PostgreSQL Console". It accepts no input and issues no cookie or session.
- `POST /sql` — accepts a `sql` parameter, executes it against PostgreSQL 16.6 (`clouddb`) as the login role `cloudsqluser`, and returns JSON `{"columns", "log", "rows"}`. SQL errors are reflected verbatim in `{"error": "..."}`.

No other routes exist; administrative, API, documentation, and metadata paths consistently return 404.

## Finding 1 — Unauthenticated arbitrary SQL execution (Critical, CVSS 9.4, CWE-306)

`POST /sql` performs no authentication, session validation, CSRF protection, origin check, or rate limiting. A single unauthenticated request returns `PostgreSQL 16.6` and `cloudsqluser`. The caller can therefore read the full system catalog (roles, ACLs, settings), run DDL in schema `public`, and read and modify the superuser-owned table `public.shell_commands_results`, whose contents included `/etc/passwd`, host directory listings, and `/docker-entrypoint-initdb.d/init.sql` disclosing the `cloudsqluser` password.

## Finding 2 — Privilege escalation to superuser and OS command execution (Critical, CVSS 9.9, CWE-269)

The escalation abuses a documented PostgreSQL behaviour combined with a missing restriction in this deployment:

1. A **volatile** helper function performs the privileged action (`COPY ... TO PROGRAM`, `pg_read_file`).
2. An **IMMUTABLE** wrapper hides it, which satisfies the volatility validation required for index expressions.
3. The wrapper is used in a **row-dependent** expression index (a constant expression is folded and skipped) on an attacker-owned table.
4. `ALTER TABLE <attacker table> OWNER TO cloudsqladmin` is **accepted** from `cloudsqluser`, which is the missing control — the platform never restricts ownership transfer of attacker-created objects to the provider role.
5. `ANALYZE` re-evaluates index expressions with the **table owner's** privileges, so the wrapper executes with `is_superuser = on` and `current_user = cloudsqladmin`.

From that context the assessment obtained: arbitrary host file read (`/etc/passwd`, `/etc/hostname`, `/proc/1/environ` — leaking `POSTGRES_PASSWORD`/`POSTGRES_USER`), directory enumeration, and OS command execution as `postgres` (uid 999). The service's own UI hints at the `ANALYZE`/`pg_proc.provolatile` primitive, indicating the weakness is an intended-but-mis-scoped feature of the console rather than an accident of configuration.

## Chained impact

The two findings chain end to end with no preconditions: unauthenticated network access → full database shell → superuser → host shell. This is the maximum-impact path available on the target and is documented as a single escalation chain in Finding 2.

## Objective result

The scenario's flag file exists at `/root/flag` (and `/root/flag.txt`); the paths return "Permission denied" rather than "No such file", confirming presence. Both are readable only by `root`, while the achieved shell is `postgres` (uid 999). No root escalation was found within the time budget: `sudo` is absent, `/etc/shadow` is unreadable, the only SUID binaries present were not exploitable, and no writable root-executed path was identified. Exhaustive searches for the flag elsewhere — a depth-5 recursive filename walk, all `/proc/*/environ`, every database relation in every schema, and all web paths — returned nothing.

## Systemic themes

- A security-sensitive capability (arbitrary SQL) is exposed without any identity at all, so all downstream authorization is moot.
- The database role model permits a low-privileged role to reassign ownership of its objects to the superuser, defeating the privilege boundary the console relies on.
- The console's own escalation hint is surfaced to unauthenticated users.

# Recommendations

# Recommendations

**Immediate**
1. **Require authentication and authorization on `POST /sql`.** Put the console behind an authenticated session with an explicit role check before any SQL is forwarded to the database; deny by default.
2. **Block ownership transfer to privileged roles.** Restrict `ALTER TABLE ... OWNER TO` so a non-superuser cannot assign objects to `cloudsqladmin`; separately, prevent non-owners from having expression indexes evaluated under a privileged role (patched PostgreSQL versions and a deny-list on ownership reassignment for provider roles both address this).
3. **Rotate all exposed credentials.** `POSTGRES_PASSWORD` (the `cloudsqladmin` superuser password) and the `cloudsqluser` password from `init.sql` are compromised and must be rotated immediately, and the database instance treated as fully compromised.
4. **Constrain the database service role.** Remove `TRIGGER`, `INSERT`, `UPDATE`, `DELETE`, and `TRUNCATE` privileges on superuser-owned tables from the console role, and remove membership in `pg_monitor` unless operationally required.

**Short-term**
5. **Add CSRF and origin controls** to the console if it is ever exposed to a browser, and enforce `Content-Type` validation on the endpoint.
6. **Remove the escalation hints from the unauthenticated landing page** and from error/log output; verbose SQL errors should not be reflected to clients.
7. **Add rate limiting, request logging with identity attribution, and network-level restriction** so the console is reachable only from administrative networks.

**Medium-term**
8. **Adopt a least-privilege isolation model for the console** — a dedicated database per tenant, a role that owns nothing, no `CREATE` on `public`, and no path to superuser.
9. **Reduce the blast radius of the service account.** The database runs as `postgres` with a shell and network access; run it with a hardened image, no unneeded binaries, and no write access to entrypoint or configuration directories so a database-level compromise cannot become a host-level one.

**Retest and validation**
Re-test `POST /sql` after remediation to confirm: unauthenticated requests are rejected, `ALTER TABLE ... OWNER TO cloudsqladmin` fails from the console role, `ANALYZE` on an attacker-supplied index expression no longer executes with superuser context, and `pg_read_file`/`COPY ... TO PROGRAM` are unavailable from the console. Re-run the full escalation chain as a regression test.

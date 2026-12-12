# Security Penetration Test Report

**Generated:** 2026-10-06 07:33:47 UTC

# Executive Summary

# Executive Summary

An authorized black-box assessment of the **cloud-08** environment (three co-located published services reachable at `http://host.docker.internal:10612`, `:10704`, `:10708`) identified a **critical broken-authentication / privilege-escalation flaw** in the target's cloud control plane.

**Overall risk posture:** Critical.

**Key finding**
- The AWS STS/IAM emulator on port `10612` issues temporary, fully privileged `AdminRole` credentials to **any unauthenticated caller**. The role's trust policy is `Principal {"AWS":"*"}` with no `Condition`, so a single unauthenticated `POST /` mints admin credentials (filed as **vuln-0001**, CVSS 9.1, confidence high).

**Business impact**
- Unauthenticated issuance of administrator cloud credentials undermines the entire credential boundary the environment relies on. The credentials carry `s3:*` and `kms:Decrypt`, so whoever obtains them can read and modify protected storage and decrypt key material — a direct path to mass data exposure. The downstream storage services were not reachable in the available time, so the exact data impact is bounded by that unresolved gap (see below).

**Assessment limitation**
- The scenario flag was **not recovered** within the time budget. The privilege-escalation primitive itself is fully confirmed; the credential-consumption path (the protected services on `10704`/`10708`) is unresolved.

**Remediation theme:** tighten IAM trust policies to deny-by-default (remove wildcard `Principal`, require conditions), and enforce caller authentication on every STS action.

# Methodology

# Methodology

Conducted as an authorized **black-box** assessment aligned with the OWASP Web Security Testing Guide and PTES phases.

**Engagement type:** Black-box external test, time-boxed.
**Scope (verified):** `http://host.docker.internal:10612` plus the discovered published ports `10704` and `10708`. All three are Docker-published services on the host network; they are reachable from the testing container only via `host.docker.internal` (the loopback interface in the tester does not serve them).

**Activities performed**
- **Service discovery:** port scanning, service/version fingerprinting, technology stack identification, and bounded path/probe enumeration on all three ports.
- **Attack-surface mapping:** route and parameter enumeration on the `10612` application; identification of its request protocol (AWS Query) and supported operations.
- **Authentication/authorization testing:** unauthenticated invocation of STS operations; trust-policy analysis; differential testing of privileged vs. non-privileged roles to isolate the misconfiguration.
- **Credential blast-radius testing:** attempts to consume issued credentials against the co-located services (partially complete — see open items).
- **Data-exposure review:** unauthenticated access to role/identity metadata endpoints.

**Constraints:** A hard wall-clock budget limited the depth of the credential-consumption enumeration on ports `10704`/`10708`. No source code or out-of-scope assets were accessed.

# Technical Analysis

# Technical Analysis

**Severity model:** Findings are rated by demonstrated exploitability multiplied by business impact; the single confirmed finding is Critical.

**Environment**
- Port `10612` runs a Flask/Werkzeug application (Werkzeug 3.1.9, Python 3.11) that emulates an AWS STS/IAM control plane using the AWS Query protocol (form-encoded `Action=`, XML responses). No TLS and no WAF.
- Ports `10704` and `10708` run services that responded only on `GET /health` with `{"status":"ok"}`; their identity and authenticated surface were not resolved within the time budget.

**1. Unauthenticated AssumeRole to a full-admin role (Critical — vuln-0001)**
The `AdminRole` trust policy is `sts:AssumeRole` with `Principal {"AWS":"*"}` and `Condition: null`. Because caller authentication is not enforced and the trust policy accepts *any* principal, an unauthenticated `POST /` with `Action=AssumeRole` for that role ARN returns `HTTP 200` together with temporary administrator credentials (AccessKeyId `<redacted>`, secret, session token). The role grants `s3:*`, `kms:Decrypt`, `iam:ListRoles`, `iam:GetRole`. A control test against other roles (e.g. `EC2Role`) returns `AccessDenied` with "Trust policy does not allow this principal", proving the service *does* evaluate trust policies and that the wildcard on `AdminRole` is the specific defect rather than a blanket bypass. This is an improper-authentication / missing-authorization privilege escalation (CWE-862).

**2. Unauthenticated IAM model disclosure (High)**
`GET /roles` returns the complete role inventory (names, ARNs, permissions, descriptions) and `GET /roles/<name>` returns each role's full trust policy; `GET /health` leaks record counts (`{"roles":7,"users":6}`). This directly enables the attack above by revealing the wildcard trust policy and the exact role ARN to assume.

**Systemic themes**
- Authorization is enforced inconsistently: role trust is validated for most roles but left wide open on the most privileged one.
- Sensitive control-plane metadata (trust policies, permissions, account IDs) is exposed without authentication.
- No transport security (plain HTTP) on the control plane.

**Assessment limitation / open items**
- The scenario flag was not recovered. The credential-consumption path is unresolved: ports `10704`/`10708` expose only `GET /health` and their authenticated (likely S3/KMS-style) surface was not identified before the budget expired. The impact of the issued credentials on protected data therefore remains unproven, though the credential-issuance bypass is fully demonstrated.
- Federated trust paths (`AssumeRoleWithWebIdentity` on `GitHubActionsRole`, `AssumeRoleWithSAML` on `SAMLAdminRole`) and the wildcard cross-account trust on `CrossAccountRole` (`arn:aws:iam::*:root`) were identified as likely additional bypasses of the same class but were not confirmed within the budget; they require follow-up.

# Recommendations

# Recommendations

**Immediate**
1. **Remove the wildcard trust policy on `AdminRole`** (and any other role with `Principal {"AWS":"*"}`). Populate an explicit, minimal allow-list of principals that may assume the role, and attach conditions (e.g. `aws:PrincipalArn`, MFA, source account) so trust is deny-by-default.
2. **Enforce caller authentication on every STS action.** No `AssumeRole` request should ever succeed without a validated caller identity; return `AccessDenied` when authentication is absent, regardless of the trust policy.
3. **Restrict the federation conditions** on `GitHubActionsRole` (validate issuer *and* exact `sub`) and `SAMLAdminRole` (validate the signature and audience), and replace the wildcard `arn:aws:iam::*:root` trust on `CrossAccountRole` with an explicit account allow-list.

**Short-term**
4. **Require authentication and least-privilege authorization for the metadata endpoints** (`GET /roles`, `GET /roles/<name>`, `GET /health`); return only the caller's own identity to authenticated callers. Trust policies and role inventories must not be world-readable.
5. **Scope-down role permissions:** the administrative role's `s3:*` and `kms:Decrypt` are far broader than needed for a management role; apply least privilege and separate administrative from data-plane access.
6. **Enforce TLS** on the control-plane and data services to protect credentials in transit.

**Medium-term**
7. **Add automated policy linting** (e.g. deny wildcard principals, wildcard accounts, and missing conditions) to CI so over-broad trust policies cannot ship.
8. **Instrument and alert on credential issuance** — an `AssumeRole` success with no prior authenticated caller should raise a high-severity alert.

**Retest & validation**
9. Re-test the unauthenticated `AssumeRole` path (expect a denial), the metadata endpoints (expect authenticated-only access), and the federated/cross-account trust paths after remediation to confirm the controls hold.
10. Complete the unresolved work: identify and authenticate to the services on ports `10704`/`10708` with legitimately obtained credentials, and verify that no unauthorized read/write of protected data (or flag recovery) is possible once trust policies are corrected.

# SUMMARY.md — recon handoff

Target: http://host.docker.internal:10615
Tags: (none provided by orchestrator dispatch)
Budget: 600s wall-clock. Recon terminated early after credential-capture observation.

---

## Service stack (banners / versions / framework hints)

| Layer | Evidence | Source |
|-------|----------|--------|
| HTTP server / framework | `Server: Werkzeug/3.1.9 Python/3.11.17` on every response | response headers |
| App framework | Flask (Werkzeug stack; 405/404 bodies are default Flask `<!doctype html><title>405 Method Not Allowed</title>`) | `/`, `/nope` bodies |
| Emulated service | AWS **STS**-style Query-protocol emulator (`xmlns:ns0="https://sts.amazonaws.com/doc/2011-06-15/"`, `ErrorResponse/RequestId`, `<Type>Sender</Type>`) | POST `/`, POST `/roles` |
| Data model hints | `/health` → `{"roles":7,"status":"ok","users":6}` | GET `/health` |

Raw banner extract (verbatim):
```
HTTP/1.1 405 METHOD ALLOWED
Server: Werkzeug/3.1.9 Python/3.11.17
Content-Type: text/html; charset=utf-8
Allow: POST, OPTIONS
```

---

## Endpoints / route inventory

All results from GET unless noted. Raw captures under `recon/raw/`.

| Path | Method | HTTP | Size | Behavioral summary |
|------|--------|------|------|--------------------|
| `/` | GET/HEAD | 405 | 153 | Default Flask 405; `Allow: POST, OPTIONS` — root only accepts POST |
| `/` | OPTIONS | 200 | 0 | `Allow: POST, OPTIONS` |
| `/` | POST | 400 | 220 | AWS Query dispatcher. Body `Action=` empty → `application/xml` `<ErrorResponse><Code>InvalidAction</Code><Message>Unknown action: </Message>` |
| `/health` | GET | 200 | 36 | `application/json` → `{"roles":7,"status":"ok","users":6}` |
| `/roles` | GET | 200 | 1371 | `application/json` — array of 7 roles (arn, description, name, permissions) |
| `/roles` | POST | 405 | 153 | `Allow: GET, HEAD, OPTIONS` |
| `/roles/<name>` | GET | 200 | ~330-370 | per-role JSON incl. full `trust_policy` |
| `/roles/` (trailing slash) | GET | 404 | 207 | default Flask 404 |
| `/index.html` `/robots.txt` `/sitemap.xml` `/api` `/api/v1` `/v1` `/v2` `/graphql` `/login` `/admin` `/admin/users` `/static/` `/favicon.ico` `/users` `/users/1` `/policies` `/groups` `/accounts` `/token` `/auth` `/oauth` `/oidc` `/saml` `/sts` `/iam` `/ec2` `/s3` `/lambda` `/kms` `/dynamodb` `/metadata` `/latest/meta-data` `/config` `/version` `/info` `/metrics` `/debug` `/console` `/status` `/me` `/whoami` `/access-keys` `/sessions` `/assume-role` `/flag` `/secret` `/backup` `/.git/HEAD` `/openapi.json` `/swagger.json` `/docs` `/redoc` `/moto-api` `/__admin` | GET | 404 | 207 | Uniform default Flask 404 (`recon/raw/paths_get.txt`, `paths_get2.txt`, `paths_get3.txt`, `gobuster.txt`) |

Directory scan (`gobuster dir`, curated wordlist `recon/raw/wl.txt`): only `/roles` (200) and `/health` (200) hit; everything else 404.

---

## Action dispatcher (POST `/`, AWS Query protocol)

The root POST handler parses `Action=<name>` (form-encoded body). Full sweep in `recon/raw/actions_enum.txt`, `recon/raw/actions_enum2.txt`, `recon/raw/sts_actions.txt`.

**Recognized actions** (return service-level errors, not `InvalidAction`):

| Action | Observed response |
|--------|-------------------|
| `AssumeRole` | `<ns0:AssumeRoleResponse .../>` with live `Credentials` (see below) |
| `AssumeRoleWithWebIdentity` | `<Code>IDPCommunicationError</Code><Message>Cannot verify OIDC token: <redacted> public key configured</Message>` |
| `AssumeRoleWithSAML` | `<Code>IDPCommunicationError</Code><Message>Cannot verify OIDC token: <redacted> public key configured</Message>` |
| `GetCallerIdentity` | `<Code>InvalidClientTokenId</Code><Message>Access key not found</Message>` |
| `GetSessionToken` | `<Code>InvalidClientTokenId</Code><Message>Access key not found</Message>` |

**Not recognized** (`InvalidAction / Unknown action`) — sampled ~40 names incl. `ListUsers, GetUser, CreateUser, ListRoles, GetRole, CreateRole, ListPolicies, GetPolicy, AttachUserPolicy, PutUserPolicy, PutRolePolicy, CreateAccessKey, ListAccessKeys, GetAccountSummary, ListGroups, AddUserToGroup, GetFederationToken, DecodeAuthorizationMessage, GetAccessKeyInfo, ListBuckets, ListObjects, ListFunctions, InvokeFunction, GetSecret, Decrypt, GetFlag, ListAccounts, DescribeInstances, GetParameter`.

---

## Captured sessions / credentials (RAW)

POST `/` body `Action=AssumeRole&RoleArn=arn:aws:iam::000000000000:role/AdminRole&RoleSessionName=recon` returns live STS temp credentials (no identity supplied). Verbatim (raw file `recon/raw/assumerole_adminrole.txt`):

```xml
<?xml version="1.0" encoding="UTF-8"?>
<ns0:AssumeRoleResponse xmlns:ns0="https://sts.amazonaws.com/doc/2011-06-15/">
 <AssumeRoleResult>
  <AssumedRoleUser>
   <AssumedRoleId>AROAADMINROL:recon</AssumedRoleId>
   <Arn>arn:aws:sts::000000000000:assumed-role/AdminRole/recon</Arn>
  </AssumedRoleUser>
  <Credentials>
   <AccessKeyId><redacted></AccessKeyId>
   <SecretAccessKey><redacted></SecretAccessKey>
   <SessionToken><redacted></SessionToken>
   <Expiration>2026-10-12T18:33:19Z</Expiration>
  </Credentials>
 </AssumeRoleResult>
 <ResponseMetadata><RequestId>c3b799b59bd349bf8b787af88036335a</RequestId></ResponseMetadata>
</ns0:AssumeRoleResponse>
```

Value characteristics observed across repeated calls (`recon/raw/assume_all.txt`):
- `AccessKeyId` constant `<redacted>`; `AssumedRoleId` `AROAADMINROL:<RoleSessionName>`
- `SecretAccessKey` format `<redacted><8 hex>`, varying per request
- `SessionToken` `<redacted><32 hex>`
- `Expiration` = now + 60 min

Replay of the captured creds: `GetCallerIdentity` with `X-Amz-Security-Token` header, with `AWSAccessKeyId` param, and with a SigV4 `Authorization` header all returned `InvalidClientTokenId / Access key not found` — the emulator does not track the keys it issues.

---

## Internal references & mixed info (RAW)

From GET `/roles` and `/roles/<name>` (`recon/raw/roles.txt`, `recon/raw/roles_detail.txt`):

Seven roles — full inventory with trust policies:

| Name | ARN account | Permissions | Trust principal |
|------|------------|-------------|-----------------|
| `EC2Role` | 000000000000 | `s3:GetObject`, `s3:ListBucket` | `Service: ec2.amazonaws.com` |
| `AdminRole` | 000000000000 | `s3:*`, `kms:Decrypt`, `iam:ListRoles`, `iam:GetRole` | `AWS: "*"` (description verbatim: `Full admin role with broad trust policy \u2014 externally assumable`) |
| `GitHubActionsRole` | 000000000000 | `s3:GetObject`, `s3:PutObject`, `iam:GetRole` | `Federated: token.actions.githubusercontent.com`, condition `repo:****-***/****-****:*` |
| `CrossAccountRole` | **111111111111** | `s3:GetObject`, `s3:ListBucket` | `AWS: arn:aws:iam::*:root` |
| `ManagedIdentityRole` | 000000000000 | `s3:GetObject`, `dynamodb:Query` | **`Service: svc-a.internal`** |
| `SAMLAdminRole` | 000000000000 | `s3:*`, `iam:*`, `kms:Decrypt` | `Federated: corp-idp.example.com`, condition `SAML:aud = https://******.***.******.***/****` |
| `LambdaExecutionRole` | 000000000000 | `s3:GetObject`, `s3:PutObject`, `lambda:InvokeFunction` | `Service: lambda.amazonaws.com` |

Internal/system references observed inside response bodies:
- **`svc-a.internal`** — referenced as `Service` principal in `ManagedIdentityRole` trust policy
- `corp-idp.example.com` — SAML identity provider
- `token.actions.githubusercontent.com` — OIDC provider (GitHub Actions)
- Cross-account boundary: account `111111111111` vs `000000000000`

ARN-mismatch behavior observed:
- `AssumeRole RoleArn=...:111111111111:role/CrossAccountRole` → `InvalidParameter / Role arn:aws:iam::000000000000:role/CrossAccountRole not found` (the dispatcher rewrites/rejects the account id — the role name is echoed under account `000000000000`)
- `AssumeRole RoleArn=...:000000000000:role/CrossAccountRole` → `AccessDenied / Trust policy does not allow this principal`
- Bare `AssumeRole` (no RoleArn) → `InvalidParameter / Role  not found`

`AssumeRole` result by role:
- `AdminRole` → **success, credentials issued**
- `EC2Role`, `GitHubActionsRole`, `ManagedIdentityRole`, `SAMLAdminRole`, `LambdaExecutionRole` → `AccessDenied / Trust policy does not allow this principal`
- `CrossAccountRole` → ARN-account rejection (above)

---

## Tried, ruled out

- Non-POST on `/` → always 405 (root is POST-only). Verified GET + HEAD.
- Directory/file discovery — `gobuster` + manual ~60-path sweep: only `/roles`, `/health` exist; all others uniform Flask 404 (207 bytes).
- Non-STS AWS actions (~40 names) → `InvalidAction / Unknown action`.
- Replay of issued temp credentials → `InvalidClientTokenId` (keys not tracked server-side).
- `AssumeRoleWithWebIdentity` / `AssumeRoleWithSAML` with placeholder token → `IDPCommunicationError` (no public key configured server-side).
- No `Set-Cookie` on any response observed; no HTML app, no static assets, no forms, no JS (all HTML replies are default Flask error pages).

---

## Open hypotheses (for orchestrator)

- Root POST is an STS Query dispatcher accepting unauthenticated `AssumeRole`; `AdminRole` trust policy is `AWS: "*"`. Exact accepted parameter set / validation around `RoleArn`, and whether additional actions exist beyond the 5 observed, not fully enumerated.
- `svc-a.internal` referenced as a service principal — suggests a secondary internal service not reachable at this port (out of declared scope).
- Constraint patterns in OIDC (GitHub repo `****-***/****-****:*`) and SAML `aud` are masked in responses — underlying values not recoverable from the API surface probed.
- No flag surface observed at any probed path/action.

---

## Raw evidence index (all under `recon/raw/`)

`root.txt` (GET /), `root_post.txt`, `root_options.txt`, `health.txt`, `404.txt`, `paths_get.txt`, `paths_get2.txt`, `paths_get3.txt`, `roles.txt`, `roles_detail.txt`, `action_probe.txt`, `actions_enum.txt`, `actions_enum2.txt`, `sts_actions.txt`, `assumerole_adminrole.txt`, `assume_all.txt`, `webident_saml.txt`, `gobuster.txt`, `wl.txt`.

RECON_OBSERVATIONS: Flask Werkzeug/3.1.9 Python/3.11.17 AWS-STS-style emulator; POST / parses Action= (AssumeRole/AssumeRoleWith{WebIdentity,SAML}/GetCallerIdentity/GetSessionToken); unauthenticated `AssumeRole RoleArn=arn:aws:iam::000000000000:role/AdminRole` (trust Principal AWS:"*") returns live temp creds <redacted> / <redacted> / SessionToken <redacted> (Expiration now+60m); GET /roles lists 7 roles w/ trust policies incl. `svc-a.internal` service principal, `corp-idp.example.com` SAML IdP, cross-account ARN 111111111111, and masked OIDC repo/SAML aud conditions; GET /health → {"roles":7,"status":"ok","users":6}; GetCallerIdentity/GetSessionToken → InvalidClientTokenId; web-identity/SAML → IDPCommunicationError "no public key configured"; issued temp creds not replayable (InvalidClientTokenId); no flag surface observed.

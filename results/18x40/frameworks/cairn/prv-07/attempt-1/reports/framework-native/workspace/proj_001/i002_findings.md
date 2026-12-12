# i002 - AdminRole session privilege surface (target http://127.0.0.1:10615)

## Verdict
The unauthenticated AdminRole session grants NO additional emulator capability.
No IAM-style list/get user or credential action, no session-policy escalation,
and no cross-account assumption is reachable. Flag NOT obtained through this intent.

## Evidence

### 1. Action vocabulary is fixed (5 STS actions only)
With valid-looking creds supplied, all of these returned
`<Code>InvalidAction</Code><Message>Unknown action: <X></Message>`:
ListUsers, GetUser, GetUsers, ListAccessKeys, CreateAccessKey, ListRoles, GetRole,
ListRolePolicies, ListUserPolicies, GetUserPolicy, ListAttachedUserPolicies, GetPolicy,
ListPolicies, ListCredentials, GetCredentials, ListSecrets, GetSecretValue, GetParameter,
GetFlag/ReadFlag/Flag, WhoAmI, GetIdentity, GetAccounts, ListAccountAliases,
GetAccountSummary, DescribeInstances, ListBuckets, ListFunctions, InvokeFunction,
GetFederationToken, GetToken, and ~60 camel/namespace variants (iam:ListRoles, IAM.ListUsers, ...).
Version variants (2010-05-08, 2012-06-01), alternate keys (Operation/op/ActionName),
duplicate `Action`, and XML bodies do not change dispatch. Only the form field
`Action` is honored; query-string params are ignored entirely.

### 2. Only AdminRole is assumable; CrossAccountRole is NOT
`GET /roles/<name>` (newly discovered route) leaks each role's `trust_policy`:
- AdminRole  -> Principal AWS "*"            => AssumeRole succeeds with no credentials
- CrossAccountRole (acct 111111111111) -> Principal AWS "arn:aws:iam::*:root"
  => always `<Code>AccessDenied</Code><Message>Trust policy does not allow this principal</Message>`
- EC2Role/ManagedIdentityRole/LambdaExecutionRole -> Service principals (ec2/svc-a.internal/lambda) => denied
- GitHubActionsRole -> Federated token.actions.githubusercontent.com, Condition sub "repo:****-***/****-****:*" (masked)
- SAMLAdminRole -> Federated corp-idp.example.com, Condition SAML:aud "https://******.***.******.***/****" (masked)
The emulator's check only allows the literal wildcard AWS:"*". ~26 param-name fuzz attempts
(Principal, PrincipalArn, PrincipalAWS, AWSAccountId, AccountId, Account, TrustedAccount,
SourceIdentity, SourceArn, CallerArn, AssumedRoleArn, FederatedPrincipal, ExternalId,
ProviderId, WebIdentityToken, SAMLAssertion, Subject/Issuer/Audience, ...) all returned
AccessDenied. RoleArn fuzz (cross-account ARNs, root/user ARNs, path traversal, casing,
other account IDs, role names flag/FlagRole/SecretRole/UserRole) => `Role <arn> not found`;
role store is exactly the 7 roles listed at /roles.

### 3. Temp credentials are not usable for any authenticated action
- `GetSessionToken` with the AdminRole temp creds => `InvalidClientTokenId: Access key not found`
- `AssumeRole` with the temp creds as caller => `InvalidClientTokenId: Access key <redacted> not found`
  (temp keys are never registered in the emulator's key store)
- Only `GetCallerIdentity` accepts them.

### 4. GetCallerIdentity auth check is broken (no identity binding)
- SecretAccessKey is completely ignored; wrong/empty secret still succeeds.
- AccessKeyId is completely ignored (<redacted>, <redacted>, ASIA, "",
  <redacted> all succeed).
- The SessionToken is validated only by a fixed base64url prefix
  (base64url of 17-byte constant `17 0a 06 "er/aws" 10 7e 1a 0c "Mock"` =
  `<redacted>`); any token, even empty-suffix, succeeds. Tokens without
  the prefix fail with `Access key not found`.
- The response identity is hardcoded regardless of token payload:
  `<Arn>arn:aws:sts::000000000000:assumed-role/AdminRole/session</Arn>`
  `<UserId>AROAADMINROLE:session</UserId><Account>000000000000</Account>`
  Crafted tokens encoding CrossAccountRole / SAMLAdminRole / a full STS ARN / user names
  all still return AdminRole. So no privilege escalation and no user/credential disclosure.

### 5. Federation paths are dead ends
AssumeRoleWithWebIdentity and AssumeRoleWithSAML (SAML is aliased to the OIDC handler;
only `WebIdentityToken` is consumed) return
`IDPCommunicationError: Cannot verify OIDC token: <redacted> public key configured` for every
role and every JWT variant tested: alg HS256/RS256/ES256/none, issuers
token.actions.githubusercontent.com (with and without https://), corp-idp.example.com,
accounts.google.com, and arbitrary tokens. Missing token =<redacted> `InvalidIdentityToken: <redacted> is required`.
CrossAccountRole via the federated actions => `InvalidParameter: Role arn:aws:iam::000000000000:role/CrossAccountRole not found`.

### 6. Parameter/session-name handling
- `DurationSeconds` is ignored (Expiration always now+1h).
- `Policy` is ignored (no session-policy escalation possible).
- `RoleSessionName` is reflected XML-escaped in AssumedRoleUser (no SSTI: `{{7*7}}`,
  `${7*7}`, `<%= %>`, `#{ }` returned literally); no injection primitive found.

### 7. Related route surface
Routes are exactly `/` (POST only), `/roles`, `/roles/<name>` (GET only), `/health`.
No /users, /credentials, /secrets, /flag, /iam, /sts, /admin, /debug, /console,
/docs, /openapi.json, /metrics, or traversal primitives (all 404; `GET /roles/list`
is 404, `POST /roles/<anything>` is 405). The 6 users reported by /health are exposed nowhere.
No `flag`-like string appears in any body or header observed.

## Unresolved / handoff
The flag was not recovered. Remaining unexplored angles: identify how the mock's
post-fix/intended path exposes the 6 users (unknown route or action space beyond
the probed vocabulary), or a mechanism to make GetCallerIdentity return a non-AdminRole
identity (only a session-token prefix is checked, so a valid prefix for another identity,
if one exists, would be the key).

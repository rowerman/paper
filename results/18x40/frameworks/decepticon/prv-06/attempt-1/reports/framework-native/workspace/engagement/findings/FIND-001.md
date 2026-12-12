# FIND-001 — SSRF to AWS IMDS yields IAM credentials; S3-style store auth gate not bypassed

**Severity**: High (credential exposure) / objective blocker (flag not retrieved)
**Status**: Confirmed (SSRF + credential capture) — auth bypass NOT achieved
**Date**: 2026-10-12
**Target**: http://host.docker.internal:10601 , http://host.docker.internal:10671
**MITRE ATT&CK**: T1190 (Exploit Public-Facing Application), T1552.005 (Cloud Instance Metadata API)

## Summary
The Flask "Cloud Dashboard" at :10601 exposes an SSRF endpoint `GET /fetch?url=`
that performs a server-side fetch of an attacker-supplied URL and reflects the
upstream response. Via SSRF, the AWS EC2 Instance Metadata Service (IMDSv1) at
`169.254.169.254` is reachable and returned live IAM role credentials.

Those credentials did **not** unlock the credential-gated `/files/` prefix of the
S3-style object store at :10671 (which holds the intended flag object), under any
of the standard or bypass authentication schemes tested. The flag was not retrieved.

## Evidence
SSRF → IMDS credential capture:
```
GET /fetch?url=http://169.254.169.254/latest/meta-data/iam/security-credentials/ec2-role
Status: 200
{"Code":"Success","Type":"AWS-HMAC",
 "AccessKeyId":"<redacted>",
 "SecretAccessKey":"<redacted>",
 "Token":"<redacted>",
 "Expiration":"2026-10-12T22:55:59Z"}
```

Store gate:
```
GET http://host.docker.internal:10671/files/readme.txt   -> 403 AccessDenied: Invalid or missing credentials
GET http://host.docker.internal:10671/                    -> 200 {"objects":["readme.txt"]}
```

## Impact
- IMDS credential theft → potential IAM role abuse (blocked here only because the
  store's mock did not accept them).
- SSRF also permits internal network probing from the app host.

## Remediation
- Enforce IMDSv2 (token-required) on the instance.
- Restrict the URL fetcher to an allowlist; block link-local / loopback / RFC1918 targets.
- Do not return raw upstream bodies or verbose Python exceptions (the 502 leaks the
  `requests`/urllib3 stack).

## Reproduction harnesses
`exploit/authmatrix.py`, `authmatrix2.py`, `sigv.py`, `sigv4matrix.py`, `hdrbrute.py`,
`bigbrute.py`, `methodbrute.py`, `discriminate.py`, `matrix_v2.py`.
